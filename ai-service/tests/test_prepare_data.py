from training.prepare_data import yolo_labels


def test_corners_become_center_and_size():
    assert yolo_labels("0.1 0.2 0.5 0.6") == "0 0.300000 0.400000 0.400000 0.400000\n"


def test_one_line_per_box():
    assert len(yolo_labels("0 0 0.5 0.5;0.5 0.5 1 1").splitlines()) == 2


def test_image_without_cartons_has_an_empty_label_file():
    assert yolo_labels("") == ""
