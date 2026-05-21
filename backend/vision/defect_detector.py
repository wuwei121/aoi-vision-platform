import time
from pathlib import Path

import cv2
import numpy as np


def detect_defects(image_path, output_path, recipe):
    start_time = time.perf_counter()
    image = cv2.imdecode(np.fromfile(str(image_path), dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Image cannot be decoded")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    background = cv2.medianBlur(blurred, 31)
    annotated = image.copy()

    measurements = measure_dimensions(gray, annotated, recipe)
    defects = locate_defects(blurred, annotated, image.shape, recipe)

    defect_count = len(defects)
    max_defect_area = round(max((item["area"] for item in defects), default=0), 4)
    total_defect_area = round(sum(item["area"] for item in defects), 4)
    result, reason = judge_result(
        recipe,
        defect_count,
        max_defect_area,
        total_defect_area,
        measurements["outer_diameter"],
        measurements["inner_diameter"],
    )

    status_color = (0, 160, 0) if result == "OK" else (0, 0, 255)
    cv2.rectangle(annotated, (12, 12), (260, 64), (255, 255, 255), -1)
    cv2.putText(
        annotated,
        f"{result} defects:{defect_count}",
        (22, 46),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        status_color,
        2,
        cv2.LINE_AA,
    )

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    cv2.imencode(".png", annotated)[1].tofile(str(output_path))
    processing_time = round((time.perf_counter() - start_time) * 1000, 2)

    return {
        "result": result,
        "defect_count": defect_count,
        "max_defect_area": max_defect_area,
        "total_defect_area": total_defect_area,
        "defect_boxes": defects,
        "outer_diameter": measurements["outer_diameter"],
        "inner_diameter": measurements["inner_diameter"],
        "center_offset": measurements["center_offset"],
        "reason": reason,
        "processing_time": processing_time,
    }


def locate_defects(blurred, annotated, image_shape, recipe):
    background = cv2.medianBlur(blurred, 31)
    dark_diff = cv2.subtract(background, blurred)
    bright_diff = cv2.subtract(blurred, background)
    defect_map = cv2.max(dark_diff, bright_diff)

    sensitivity = _clamp_float(getattr(recipe, "sensitivity", 0.6), 0.05, 1.0)
    threshold_value = int(58 - sensitivity * 38)
    _, binary = cv2.threshold(defect_map, threshold_value, 255, cv2.THRESH_BINARY)

    if getattr(recipe, "product_type", "") == "metal_washer":
        edges = cv2.Canny(blurred, 55, 150)
        edge_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
        edge_mask = cv2.dilate(edges, edge_kernel, iterations=1)
        binary[edge_mask > 0] = 0

    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    opened = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=1)
    mask = cv2.morphologyEx(opened, cv2.MORPH_CLOSE, kernel, iterations=2)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    image_area = image_shape[0] * image_shape[1]
    pixel_per_mm = max(_safe_float(getattr(recipe, "pixel_per_mm", 1), 1), 0.0001)
    min_area_px = max(12, image_area * 0.00003)

    defects = []
    for contour in contours:
        area_px = cv2.contourArea(contour)
        if area_px < min_area_px:
            continue

        x, y, width, height = cv2.boundingRect(contour)
        if _looks_like_product_boundary(x, y, width, height, area_px, image_shape, image_area):
            continue

        area = round(area_px / (pixel_per_mm * pixel_per_mm), 4)
        defect = {
            "index": len(defects) + 1,
            "x": int(x),
            "y": int(y),
            "width": int(width),
            "height": int(height),
            "area": area,
            "area_px": round(float(area_px), 2),
        }
        defects.append(defect)

        cv2.rectangle(annotated, (x, y), (x + width, y + height), (0, 0, 255), 2)
        cv2.putText(
            annotated,
            f"#{defect['index']} {area:.2f}",
            (x, max(18, y - 6)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (0, 0, 255),
            2,
            cv2.LINE_AA,
        )
    return defects


def measure_dimensions(gray, annotated, recipe):
    empty = {"outer_diameter": None, "inner_diameter": None, "center_offset": None}
    if getattr(recipe, "product_type", "") != "metal_washer":
        return empty

    pixel_per_mm = max(_safe_float(getattr(recipe, "pixel_per_mm", 1), 1), 0.0001)
    _, washer_mask = cv2.threshold(gray, 210, 255, cv2.THRESH_BINARY_INV)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    washer_mask = cv2.morphologyEx(washer_mask, cv2.MORPH_OPEN, kernel, iterations=1)
    contours, _ = cv2.findContours(washer_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return empty

    outer_contour = max(contours, key=cv2.contourArea)
    if cv2.contourArea(outer_contour) < gray.size * 0.03:
        return empty

    (outer_x, outer_y), outer_radius = cv2.minEnclosingCircle(outer_contour)
    outer_center = (int(round(outer_x)), int(round(outer_y)))

    circle_mask = np.zeros_like(gray)
    cv2.circle(circle_mask, outer_center, int(outer_radius * 0.82), 255, -1)
    bright_inside = cv2.inRange(gray, 210, 255)
    hole_mask = cv2.bitwise_and(bright_inside, circle_mask)
    hole_mask = cv2.morphologyEx(hole_mask, cv2.MORPH_OPEN, kernel, iterations=1)
    hole_contours, _ = cv2.findContours(hole_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not hole_contours:
        return empty

    inner_contour = max(hole_contours, key=cv2.contourArea)
    if cv2.contourArea(inner_contour) < gray.size * 0.005:
        return empty

    (inner_x, inner_y), inner_radius = cv2.minEnclosingCircle(inner_contour)
    inner_center = (int(round(inner_x)), int(round(inner_y)))
    center_offset_px = float(np.hypot(outer_x - inner_x, outer_y - inner_y))

    cv2.circle(annotated, outer_center, int(round(outer_radius)), (255, 128, 0), 2)
    cv2.circle(annotated, inner_center, int(round(inner_radius)), (255, 128, 0), 2)
    cv2.line(annotated, outer_center, inner_center, (255, 128, 0), 2)

    return {
        "outer_diameter": round((outer_radius * 2) / pixel_per_mm, 3),
        "inner_diameter": round((inner_radius * 2) / pixel_per_mm, 3),
        "center_offset": round(center_offset_px / pixel_per_mm, 3),
    }


def judge_result(
    recipe,
    defect_count,
    max_defect_area,
    total_defect_area,
    outer_diameter,
    inner_diameter,
):
    reasons = []
    max_defect_count = getattr(recipe, "max_defect_count", None)
    max_single_area = getattr(recipe, "max_single_defect_area", None)
    max_total_area = getattr(recipe, "max_total_defect_area", None)

    if max_defect_count is not None and defect_count > max_defect_count:
        reasons.append(f"缺陷数量 {defect_count} 超过阈值 {max_defect_count}")
    if max_single_area is not None and max_defect_area > max_single_area:
        reasons.append(f"最大缺陷面积 {max_defect_area} 超过阈值 {max_single_area}")
    if max_total_area is not None and total_defect_area > max_total_area:
        reasons.append(f"缺陷总面积 {total_defect_area} 超过阈值 {max_total_area}")

    _append_dimension_reason(
        reasons,
        "外径",
        outer_diameter,
        getattr(recipe, "outer_diameter_min", None),
        getattr(recipe, "outer_diameter_max", None),
    )
    _append_dimension_reason(
        reasons,
        "内径",
        inner_diameter,
        getattr(recipe, "inner_diameter_min", None),
        getattr(recipe, "inner_diameter_max", None),
    )

    if reasons:
        return "NG", "；".join(reasons)
    return "OK", "缺陷数量、缺陷面积和尺寸均在配方阈值内"


def _append_dimension_reason(reasons, label, value, min_value, max_value):
    if value is None:
        return
    if min_value is not None and value < min_value:
        reasons.append(f"{label} {value}mm 低于下限 {min_value}mm")
    if max_value is not None and value > max_value:
        reasons.append(f"{label} {value}mm 高于上限 {max_value}mm")


def _looks_like_product_boundary(x, y, width, height, area_px, image_shape, image_area):
    image_height, image_width = image_shape[:2]
    covers_wide_region = width > image_width * 0.42 or height > image_height * 0.42
    very_large_area = area_px > image_area * 0.035
    touches_border = x <= 2 or y <= 2 or x + width >= image_width - 2 or y + height >= image_height - 2
    return (covers_wide_region and very_large_area) or (touches_border and area_px > image_area * 0.01)


def _safe_float(value, default):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _clamp_float(value, min_value, max_value):
    return max(min_value, min(max_value, _safe_float(value, min_value)))
