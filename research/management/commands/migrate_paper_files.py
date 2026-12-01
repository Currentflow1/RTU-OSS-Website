
import csv
import hashlib
from pathlib import Path, PurePosixPath

from django.apps import apps
from django.core.management.base import BaseCommand, CommandError
from django.db import connections


class Command(BaseCommand):
    help = "Migrate legacy SQLite research PDF files to Supabase Storage."

    def add_arguments(self, parser):
        parser.add_argument(
            "--execute",
            action="store_true",
            help="Actually upload missing files. Without this flag, runs a dry run.",
        )
        parser.add_argument(
            "--report",
            default="paper_file_migration_report.csv",
            help="Path for the CSV migration report.",
        )

    @staticmethod
    def sha256(data):
        return hashlib.sha256(data).hexdigest()

    @staticmethod
    def read_storage_file(storage, name):
        with storage.open(name, "rb") as file:
            return file.read()

    def handle(self, *args, **options):
        execute = options["execute"]
        report_path = Path(options["report"])

        source_db = connections["source"]
        paper_model = apps.get_model("research", "ResearchPaper")
        storage = paper_model._meta.get_field("document").storage

        client = storage.connection.meta.client
        bucket = storage.bucket_name

        self.stdout.write(
            self.style.WARNING(
                "MODE: ACTUAL MIGRATION" if execute else "MODE: DRY RUN"
            )
        )

        # Read the legacy PDF records.
        with source_db.cursor() as cursor:
            cursor.execute("""
                SELECT paper_id, filename, content_type, data
                FROM research_paperfile
                ORDER BY paper_id
            """)
            rows = cursor.fetchall()

        # Read existing FileField references from the source database.
        documents = dict(
            paper_model.objects.using("source").values_list("id", "document")
        )

        # Validate all local records before performing any upload.
        errors = []
        prepared = []
        seen_paths = set()

        for paper_id, filename, content_type, data in rows:
            data = bytes(data)
            expected_path = f"research/papers/{filename}"
            document_path = documents.get(paper_id)

            if document_path != expected_path:
                errors.append(
                    f"Paper {paper_id}: expected {expected_path}, "
                    f"found {document_path}"
                )
                continue

            if (
                not filename
                or PurePosixPath(filename).name != filename
                or "\\" in filename
                or filename in {".", ".."}
            ):
                errors.append(f"Paper {paper_id}: unsafe filename")
                continue

            if not filename.lower().endswith(".pdf"):
                errors.append(f"Paper {paper_id}: not a PDF filename")
                continue

            if not data.startswith(b"%PDF-"):
                errors.append(f"Paper {paper_id}: invalid PDF signature")
                continue

            if content_type != "application/pdf":
                errors.append(
                    f"Paper {paper_id}: unexpected content type "
                    f"{content_type}"
                )
                continue

            if expected_path in seen_paths:
                errors.append(f"Duplicate destination path: {expected_path}")
                continue

            seen_paths.add(expected_path)

            prepared.append({
                "paper_id": paper_id,
                "filename": filename,
                "path": expected_path,
                "data": data,
                "size": len(data),
                "sha256": self.sha256(data),
            })

        if errors:
            for error in errors:
                self.stderr.write(self.style.ERROR(error))

            raise CommandError(
                f"Local validation failed with {len(errors)} error(s). "
                "No files were uploaded."
            )

        self.stdout.write(
            f"Local validation passed: {len(prepared)} PDF files."
        )

        results = []
        uploaded = 0
        skipped = 0
        failures = 0

        for item in prepared:
            path = item["path"]

            result = {
                "paper_id": item["paper_id"],
                "filename": item["filename"],
                "path": path,
                "size": item["size"],
                "sha256": item["sha256"],
                "status": "",
                "details": "",
            }

            try:
                object_key = storage._normalize_name(path)

                if storage.exists(path):
                    existing_data = self.read_storage_file(storage, path)
                    existing_hash = self.sha256(existing_data)

                    if existing_hash == item["sha256"]:
                        result["status"] = "skipped_matching"
                        result["details"] = "Existing object matches source."
                        skipped += 1
                    else:
                        result["status"] = "conflict"
                        result["details"] = (
                            "Object exists but its SHA-256 differs. "
                            "Not overwritten."
                        )
                        failures += 1

                elif not execute:
                    result["status"] = "would_upload"
                    result["details"] = "Object does not exist."
                
                else:
                    client.put_object(
                        Bucket=bucket,
                        Key=object_key,
                        Body=item["data"],
                        ContentType="application/pdf",
                    )

                    uploaded_data = self.read_storage_file(storage, path)
                    uploaded_hash = self.sha256(uploaded_data)

                    if uploaded_hash != item["sha256"]:
                        result["status"] = "verification_failed"
                        result["details"] = (
                            "Uploaded object SHA-256 does not match source."
                        )
                        failures += 1
                    else:
                        result["status"] = "uploaded_verified"
                        result["details"] = "Upload and SHA-256 verified."
                        uploaded += 1

            except Exception as exc:
                result["status"] = "error"
                result["details"] = str(exc)
                failures += 1

            results.append(result)

            self.stdout.write(
                f"{result['paper_id']}: "
                f"{result['filename']} -> {result['status']}"
            )

        # Write the migration report.
        report_path.parent.mkdir(parents=True, exist_ok=True)

        with report_path.open(
            "w",
            newline="",
            encoding="utf-8-sig",
        ) as report_file:
            writer = csv.DictWriter(
                report_file,
                fieldnames=[
                    "paper_id",
                    "filename",
                    "path",
                    "size",
                    "sha256",
                    "status",
                    "details",
                ],
            )
            writer.writeheader()
            writer.writerows(results)

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS("Migration audit complete."))
        self.stdout.write(f"Total source PDFs: {len(prepared)}")
        self.stdout.write(f"Uploaded and verified: {uploaded}")
        self.stdout.write(f"Existing matching files: {skipped}")
        self.stdout.write(f"Failures/conflicts: {failures}")
        self.stdout.write(f"Report: {report_path.resolve()}")

        if not execute:
            self.stdout.write(
                self.style.WARNING(
                    "This was a dry run. No PDF files were uploaded."
                )
            )

        if failures:
            raise CommandError(
                f"Migration finished with {failures} failure(s). "
                "Review the CSV report."
            )
