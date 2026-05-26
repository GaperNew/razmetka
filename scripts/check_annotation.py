import json
from pathlib import Path
from collections import Counter, defaultdict


EXPORT_PATH = Path(r"C:\Dev\razmetka\data\annotated\lbstudioproj.json")


def get_image_name(task):
    image_value = task.get("data", {}).get("image", "")
    return Path(image_value).name


def get_results(task):
    annotations = task.get("annotations", [])
    if not annotations:
        return []

    # Берём первую аннотацию задачи
    return annotations[0].get("result", [])


def main():
    if not EXPORT_PATH.exists():
        print(f"Файл не найден: {EXPORT_PATH}")
        return

    with open(EXPORT_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    total_tasks = len(data)
    annotated_tasks = 0
    empty_tasks = []

    label_counter = Counter()
    polygon_counter_by_image = defaultdict(int)
    labels_by_image = defaultdict(list)

    for task in data:
        image_name = get_image_name(task)
        results = get_results(task)

        if results:
            annotated_tasks += 1
        else:
            empty_tasks.append(image_name)

        for result in results:
            value = result.get("value", {})
            labels = value.get("polygonlabels", [])

            for label in labels:
                label_counter[label] += 1
                labels_by_image[image_name].append(label)
                polygon_counter_by_image[image_name] += 1

    print("=" * 60)
    print("ОБЩАЯ СТАТИСТИКА")
    print("=" * 60)
    print(f"Всего задач: {total_tasks}")
    print(f"Размечено задач: {annotated_tasks}")
    print(f"Пустых задач: {len(empty_tasks)}")

    print("\nПолигоны по классам:")
    for label, count in label_counter.items():
        print(f"  {label}: {count}")

    print("\nСреднее число полигонов на изображение:")
    if total_tasks:
        avg_polygons = sum(polygon_counter_by_image.values()) / total_tasks
        print(f"  {avg_polygons:.2f}")

    print("\nПроверка road/crosswalk по именам файлов:")
    crosswalk_images = [name for name in labels_by_image if name.startswith("crosswalk")]
    road_images = [name for name in labels_by_image if name.startswith("road")]

    crosswalk_with_crosswalk_label = [
        name for name in crosswalk_images
        if "crosswalk" in labels_by_image[name]
    ]

    road_with_crosswalk_label = [
        name for name in road_images
        if "crosswalk" in labels_by_image[name]
    ]

    road_without_road_surface = [
        name for name in road_images
        if "road_surface" not in labels_by_image[name]
    ]

    crosswalk_without_road_surface = [
        name for name in crosswalk_images
        if "road_surface" not in labels_by_image[name]
    ]

    print(f"Изображений crosswalk_* с классом crosswalk: {len(crosswalk_with_crosswalk_label)}")
    print(f"Изображений road_* с ошибочным crosswalk: {len(road_with_crosswalk_label)}")
    print(f"road_* без road_surface: {len(road_without_road_surface)}")
    print(f"crosswalk_* без road_surface: {len(crosswalk_without_road_surface)}")

    if empty_tasks:
        print("\nПустые задачи:")
        for name in empty_tasks[:20]:
            print(f"  {name}")
        if len(empty_tasks) > 20:
            print(f"  ... ещё {len(empty_tasks) - 20}")

    if road_with_crosswalk_label:
        print("\nПроверь road_* изображения, где почему-то есть crosswalk:")
        for name in road_with_crosswalk_label:
            print(f"  {name}")

    if road_without_road_surface:
        print("\nПроверь road_* изображения без road_surface:")
        for name in road_without_road_surface:
            print(f"  {name}")

    if crosswalk_without_road_surface:
        print("\nПроверь crosswalk_* изображения без road_surface:")
        for name in crosswalk_without_road_surface:
            print(f"  {name}")

    print("\nГотово.")


if __name__ == "__main__":
    main()