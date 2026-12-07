(function () {
    const COLORS = ["#6f4328", "#5d765d", "#c9a27e", "#a65d6a", "#8a8a5c", "#d8c3a8"];
    const INK = "#765c48";
    const GRID = "#eadcc9";

    Chart.defaults.font.family = "inherit";

    function fmt(value, unit) {
        return Number(value).toLocaleString() + (unit || "");
    }

    document.querySelectorAll("canvas[data-chart-data]").forEach(function (canvas) {
        const spec = JSON.parse(
            document.getElementById(canvas.dataset.chartData).textContent
        );
        const circular = spec.type === "doughnut" || spec.type === "pie";
        const isLine = spec.type === "line";

        const datasets = spec.datasets.map(function (series, i) {
            const color = COLORS[i % COLORS.length];

            if (circular) {
                return {
                    label: series.label,
                    data: series.data,
                    backgroundColor: COLORS.slice(0, spec.labels.length),
                    borderColor: "#ffffff",
                    borderWidth: 2,
                };
            }

            if (isLine) {
                return {
                    label: series.label,
                    data: series.data,
                    borderColor: color,
                    backgroundColor: color + "26",
                    fill: spec.datasets.length === 1,
                    tension: 0.3,
                    borderWidth: 2.5,
                    pointRadius: 3,
                    pointHoverRadius: 5,
                };
            }

            return {
                label: series.label,
                data: series.data,
                backgroundColor: color,
                borderRadius: 4,
                maxBarThickness: 48,
            };
        });

        const options = {
            responsive: true,
            maintainAspectRatio: false,
            indexAxis: spec.horizontal ? "y" : "x",
            plugins: {
                legend: {
                    display: circular || spec.datasets.length > 1,
                    position: "bottom",
                    labels: { color: INK, usePointStyle: true, boxWidth: 8 },
                },
                tooltip: {
                    callbacks: {
                        label: function (ctx) {
                            if (circular) {
                                const sum = ctx.dataset.data.reduce(function (a, b) {
                                    return a + b;
                                }, 0);
                                const share = (ctx.parsed / sum * 100).toFixed(1);
                                return " " + ctx.label + ": " + fmt(ctx.parsed) + " (" + share + "%)";
                            }

                            const value = spec.horizontal ? ctx.parsed.x : ctx.parsed.y;
                            return " " + ctx.dataset.label + ": " + fmt(value, spec.unit);
                        },
                    },
                },
            },
        };

        if (circular) {
            options.cutout = spec.type === "doughnut" ? "62%" : 0;
        } else {
            const valueAxis = {
                beginAtZero: spec.beginAtZero,
                stacked: spec.stacked,
                grid: { color: GRID },
                ticks: {
                    color: INK,
                    callback: function (v) { return fmt(v, spec.unit); },
                },
            };
            const categoryAxis = {
                stacked: spec.stacked,
                grid: { display: false },
                ticks: { color: INK },
            };

            options.scales = spec.horizontal
                ? { x: valueAxis, y: categoryAxis }
                : { x: categoryAxis, y: valueAxis };
        }

        new Chart(canvas, {
            type: spec.type,
            data: { labels: spec.labels, datasets: datasets },
            options: options,
        });
    });
})();