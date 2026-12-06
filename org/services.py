from django.utils.text import slugify


def generate_unique_slug(model, title, exclude_pk=None):
    base = slugify(title) or "item"
    slug, counter = base, 2

    qs = model.objects.all()
    if exclude_pk:
        qs = qs.exclude(pk=exclude_pk)

    while qs.filter(slug=slug).exists():
        slug = f"{base}-{counter}"
        counter += 1

    return slug