"""SVG path helpers for the 24px icon grid."""


def n(v):
    s = ("%.2f" % float(v)).rstrip("0").rstrip(".")
    return s if s else "0"


def sp_rect(x, y, w, h, r=0.0):
    """Rounded rectangle as a closed subpath (clockwise)."""
    r = max(0.0, min(float(r), w / 2.0, h / 2.0))
    if r <= 0:
        return "M%s %sH%sV%sH%sZ" % (n(x), n(y), n(x + w), n(y + h), n(x))
    return (
        "M%s %sH%sA%s %s 0 0 1 %s %s"
        "V%sA%s %s 0 0 1 %s %s"
        "H%sA%s %s 0 0 1 %s %s"
        "V%sA%s %s 0 0 1 %s %sZ"
    ) % (
        n(x + r), n(y), n(x + w - r), n(r), n(r), n(x + w), n(y + r),
        n(y + h - r), n(r), n(r), n(x + w - r), n(y + h),
        n(x + r), n(r), n(r), n(x), n(y + h - r),
        n(y + r), n(r), n(r), n(x + r), n(y),
    )


def sp_circle(cx, cy, r):
    """Circle as a closed subpath."""
    return ("M%s %sA%s %s 0 1 0 %s %sA%s %s 0 1 0 %s %sZ"
            % (n(cx - r), n(cy), n(r), n(r), n(cx + r), n(cy),
               n(r), n(r), n(cx - r), n(cy)))


def sp_poly(points):
    """Polygon from (x, y) tuples."""
    body = "L".join("%s %s" % (n(p[0]), n(p[1])) for p in points[1:])
    return "M%s %s" % (n(points[0][0]), n(points[0][1])) + "L" + body + "Z"


def sp_arrow(p0, p1, w=3.0, hw=6.6, hl=5.0):
    """Filled arrow polygon from p0 to tip p1."""
    import math
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    bx, by = x1 - ux * hl, y1 - uy * hl
    pts = [
        (x0 + nx * w / 2, y0 + ny * w / 2),
        (bx + nx * w / 2, by + ny * w / 2),
        (bx + nx * hw / 2, by + ny * hw / 2),
        (x1, y1),
        (bx - nx * hw / 2, by - ny * hw / 2),
        (bx - nx * w / 2, by - ny * w / 2),
        (x0 - nx * w / 2, y0 - ny * w / 2),
    ]
    return sp_poly(pts)


def sp_line(x1, y1, x2, y2):
    return "M%s %sL%s %s" % (n(x1), n(y1), n(x2), n(y2))
