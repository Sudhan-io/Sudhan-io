import os
from lxml import etree

SVG_NS = "http://www.w3.org/2000/svg"
#etree.register_namespace("", SVG_NS)


def el(tag, attrib=None, text=None):
    node = etree.Element(f"{{{SVG_NS}}}{tag}", attrib or {})
    if text is not None:
        node.text = text
    return node


def style_snake_svg(filepath, is_dark=True):
    if not os.path.exists(filepath):
        print(f"Skipping missing file: {filepath}")
        return

    tree = etree.parse(filepath)
    root = tree.getroot()

    vb = root.get("viewBox")
    if vb:
        vx, vy, vw, vh = [float(v) for v in vb.replace(",", " ").split()]
    else:
        vx, vy = 0.0, 0.0
        vw = float(root.get("width", "880").replace("px", ""))
        vh = float(root.get("height", "192").replace("px", ""))

    pad_x, pad_top, pad_bottom = 18.0, 34.0, 14.0
    nx = vx - pad_x
    ny = vy - pad_top
    nw = vw + pad_x * 2
    nh = vh + pad_top + pad_bottom

    target_w = 985
    target_h = round(target_w * (nh / nw))
    root.set("viewBox", f"{nx:.1f} {ny:.1f} {nw:.1f} {nh:.1f}")
    root.set("width", f"{target_w}px")
    root.set("height", f"{target_h}px")

    if is_dark:
        title_fill = "#33ff66"
        live_fill = "#ff2a2a"
        divider_stroke = "#102b1b"
        css = """
        :root, svg {
          --cb: #163322 !important;
          --cs: #ff2a2a !important;
          --ce: #0e1c14 !important;
          --c0: #0e1c14 !important;
          --c1: #0e4429 !important;
          --c2: #006d32 !important;
          --c3: #26a641 !important;
          --c4: #33ff66 !important;
        }
        rect.crt-bg {
          fill: #050a07 !important;
          stroke: #163824 !important;
          stroke-width: 1.5px !important;
        }
        rect.crt-pat {
          fill: #000000 !important;
          fill-opacity: 0.22 !important;
          stroke: none !important;
        }
        rect.crt-scan {
          fill: url(#crt-scanlines) !important;
          stroke: none !important;
        }
        .s { fill: #ff2a2a !important; filter: url(#snake-glow); }
        .s.s0 { fill: #ff6666 !important; }
        .s.s1 { fill: #ff2a2a !important; }
        .s.s2 { fill: #cc1616 !important; }
        .s.s3 { fill: #8a0e0e !important; }
        .u { filter: url(#green-glow); }
        """
    else:
        title_fill = "#1f2328"
        live_fill = "#cf222e"
        divider_stroke = "#dde3e8"
        css = """
        :root, svg {
          --cb: #d8dee4 !important;
          --cs: #cf222e !important;
          --ce: #e6ece8 !important;
          --c0: #e6ece8 !important;
          --c1: #9be9a8 !important;
          --c2: #40c463 !important;
          --c3: #30a14e !important;
          --c4: #216e39 !important;
        }
        rect.crt-bg {
          fill: #f3f6f4 !important;
          stroke: #d0d7de !important;
          stroke-width: 1.5px !important;
        }
        rect.crt-pat {
          fill: #000000 !important;
          fill-opacity: 0.03 !important;
          stroke: none !important;
        }
        rect.crt-scan {
          fill: url(#crt-scanlines) !important;
          stroke: none !important;
        }
        .s { fill: #cf222e !important; }
        .s.s0 { fill: #ff3b47 !important; }
        .s.s1 { fill: #cf222e !important; }
        .s.s2 { fill: #a40e26 !important; }
        .s.s3 { fill: #6e0819 !important; }
        """

    defs = el("defs")

    if is_dark:
        snake_glow = el("filter", {
            "id": "snake-glow",
            "x": "-100%", "y": "-100%", "width": "300%", "height": "300%"
        })
        snake_glow.append(el("feGaussianBlur", {"stdDeviation": "2.2", "result": "blur"}))
        m1 = el("feMerge")
        m1.append(el("feMergeNode", {"in": "blur"}))
        m1.append(el("feMergeNode", {"in": "SourceGraphic"}))
        snake_glow.append(m1)
        defs.append(snake_glow)

        green_glow = el("filter", {
            "id": "green-glow",
            "x": "-50%", "y": "-50%", "width": "200%", "height": "200%"
        })
        green_glow.append(el("feGaussianBlur", {"stdDeviation": "1.2", "result": "blur"}))
        m2 = el("feMerge")
        m2.append(el("feMergeNode", {"in": "blur"}))
        m2.append(el("feMergeNode", {"in": "SourceGraphic"}))
        green_glow.append(m2)
        defs.append(green_glow)

    scan = el("pattern", {
        "id": "crt-scanlines",
        "width": "4", "height": "4",
        "patternUnits": "userSpaceOnUse"
    })
    scan.append(el("rect", {"class": "crt-pat", "width": "4", "height": "2"}))
    defs.append(scan)

    bg = el("rect", {
        "class": "crt-bg",
        "x": f"{nx + 0.75:.2f}", "y": f"{ny + 0.75:.2f}",
        "width": f"{nw - 1.5:.2f}", "height": f"{nh - 1.5:.2f}",
        "rx": "14"
    })

    header_y = ny + 22.0
    title = el("text", {
        "x": f"{nx + 20:.1f}", "y": f"{header_y:.1f}",
        "fill": title_fill,
        "font-family": "'Lucida Console', 'Courier New', monospace",
        "font-size": "12px",
        "opacity": "0.9"
    }, "root@fsociety:~/activity# ./snk --crt")

    live = el("text", {
        "x": f"{nx + nw - 20:.1f}", "y": f"{header_y:.1f}",
        "fill": live_fill,
        "font-family": "'Lucida Console', 'Courier New', monospace",
        "font-size": "11px",
        "font-weight": "bold",
        "text-anchor": "end"
    }, "● LIVE")

    divider = el("line", {
        "x1": f"{nx + 18:.1f}", "y1": f"{ny + 31:.1f}",
        "x2": f"{nx + nw - 18:.1f}", "y2": f"{ny + 31:.1f}",
        "stroke": divider_stroke, "stroke-width": "1"
    })

    root.insert(0, defs)
    root.insert(1, bg)
    root.insert(2, title)
    root.insert(3, live)
    root.insert(4, divider)

    root.append(el("style", text=css))
    root.append(el("rect", {
        "class": "crt-scan",
        "x": f"{nx:.1f}", "y": f"{ny:.1f}",
        "width": f"{nw:.1f}", "height": f"{nh:.1f}",
        "rx": "14",
        "pointer-events": "none"
    }))

    tree.write(filepath, encoding="utf-8", xml_declaration=True)
    print(f"Styled {filepath} ({target_w}x{target_h}, dark={is_dark})")


if __name__ == "__main__":
    style_snake_svg("dist/github-snake-dark.svg", is_dark=True)
    style_snake_svg("dist/github-snake.svg", is_dark=False)
