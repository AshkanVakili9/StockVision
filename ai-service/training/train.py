"""Fine-tune YOLO on data/carton and save the best weights to models/carton.pt."""

import argparse
import shutil

from ultralytics import YOLO

from training.prepare_data import DATASET, ROOT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="yolo26n.pt", help="starting weights")
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument(
        "--batch", type=int, default=16, help="lower it if the GPU runs out of memory"
    )
    parser.add_argument("--device", help="0 for the first GPU, or cpu; default: GPU if available")
    args = parser.parse_args()

    model = YOLO(args.model)
    model.train(
        data=DATASET / "data.yaml",
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        patience=25,
        project=ROOT / "runs",
        name="carton",
    )
    target = ROOT / "models" / "carton.pt"
    shutil.copy(model.trainer.best, target)
    print(f"Best weights saved to {target}")


if __name__ == "__main__":
    main()
