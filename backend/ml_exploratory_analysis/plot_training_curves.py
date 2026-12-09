"""
plot_training_curves.py — Plot the CatBoost training curves from the catboost_info/ logs.

CatBoost writes its training log to catboost_info/ in the folder the training was
started from, and every run overwrites it. The logs in the repo are:
  - backend/catboost_info/                         -> 6-feature model (100 iterations)
  - backend/ml_exploratory_analysis/catboost_info/ -> base model (300 iterations)
(The last validation row matches the validation metrics in results/model_comparison.json.)

Two charts for each model:
  - log loss per iteration, train vs validation (if the gap grows, the model overfits)
  - validation AUC per iteration (CatBoost doesn't calculate AUC on the train set)

Export: docs/images/ml/training_curves.png

Run from backend/:
    python ml_exploratory_analysis/plot_training_curves.py
"""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.constants import (
    AXIS_COLOR, BACKEND_DIR, DOCS_DIR, GRID_COLOR, TEXT_COLOR, LABEL_COLOR, ML_DIR, MUTED_TEXT_COLOR, BACKGROUND_COLOR, TRAIN_COLOR, VALIDATION_COLOR,
)

OUTPUT = Path(DOCS_DIR) / "images" / "ml" / "training_curves.png"

MODELS = [
    ("6-feature model (used by the API)", Path(BACKEND_DIR) / "catboost_info"),
    ("Base model (25 features)", Path(ML_DIR) / "catboost_info"),
]


def style_panel(panel, title, ylabel):
    """Common look of every chart."""
    panel.set_facecolor(BACKGROUND_COLOR)
    panel.set_title(title, loc="left", fontsize=11, color=TEXT_COLOR, pad=10)
    panel.set_xlabel("Iteration", fontsize=9, color=MUTED_TEXT_COLOR)
    panel.set_ylabel(ylabel, fontsize=9, color=MUTED_TEXT_COLOR)
    panel.grid(axis="y", color=GRID_COLOR, linewidth=0.8)
    panel.set_axisbelow(True)
    for side in ("top", "right", "left"):
        panel.spines[side].set_visible(False)
    panel.spines["bottom"].set_color(AXIS_COLOR)
    panel.tick_params(colors=MUTED_TEXT_COLOR, labelsize=8, length=0)


def label_line_end(panel, log, column, color, name, offset=0):
    """Put a dot and a label with the last value at the end of a line."""
    last_iter = log["iter"].iloc[-1]
    last_value = log[column].iloc[-1]
    panel.plot(last_iter, last_value, "o", color=color, markersize=5, markeredgecolor=BACKGROUND_COLOR, markeredgewidth=1.5)
    panel.annotate(f"{name} {last_value:.3f}", (last_iter, last_value), xytext=(6, offset), textcoords="offset points",
                   va="center", fontsize=8, color=LABEL_COLOR)


def label_offsets(train_end, val_end):
    """Move the two end labels apart if the values are so close that the labels would overlap."""
    gap = 0
    if abs(train_end - val_end) < 0.01:
        gap = 6
    if train_end > val_end:
        return gap, -gap
    return -gap, gap


def plot_model(panels, model_name, folder):
    """Draw the log loss chart and the AUC chart of one model."""
    train_log = pd.read_csv(folder / "learn_error.tsv", sep="\t")
    val_log = pd.read_csv(folder / "test_error.tsv", sep="\t")
    loss_panel, auc_panel = panels

    # log loss: train vs validation
    loss_panel.plot(train_log["iter"], train_log["Logloss"], color=TRAIN_COLOR, linewidth=2, label="Train")
    loss_panel.plot(val_log["iter"], val_log["Logloss"], color=VALIDATION_COLOR, linewidth=2, label="Validation")
    train_offset, val_offset = label_offsets(train_log["Logloss"].iloc[-1], val_log["Logloss"].iloc[-1])
    label_line_end(loss_panel, train_log, "Logloss", TRAIN_COLOR, "Train", train_offset)
    label_line_end(loss_panel, val_log, "Logloss", VALIDATION_COLOR, "Validation", val_offset)
    style_panel(loss_panel, f"{model_name}: log loss (lower is better)", "Log loss")
    loss_panel.legend(frameon=False, fontsize=8, labelcolor=LABEL_COLOR, loc="upper right")

    # validation AUC, with the best iteration marked
    auc_panel.plot(val_log["iter"], val_log["AUC"], color=VALIDATION_COLOR, linewidth=2)
    best = val_log.loc[val_log["AUC"].idxmax()]
    auc_panel.plot(best["iter"], best["AUC"], "o", color=VALIDATION_COLOR, markersize=5,
                   markeredgecolor=BACKGROUND_COLOR, markeredgewidth=1.5)
    auc_panel.annotate(f"best {best['AUC']:.3f} (iter {int(best['iter'])})", (best["iter"], best["AUC"]),
                       xytext=(0, 8), textcoords="offset points", ha="center", fontsize=8, color=LABEL_COLOR)
    label_line_end(auc_panel, val_log, "AUC", VALIDATION_COLOR, "final")
    style_panel(auc_panel, f"{model_name}: validation AUC (higher is better)", "AUC")

    # make the x axis a bit longer so the labels at the end fit
    for panel in panels:
        panel.set_xlim(0, val_log["iter"].iloc[-1] * 1.18)


def main():
    figure, panels = plt.subplots(len(MODELS), 2, figsize=(12, 4.2 * len(MODELS)), facecolor=BACKGROUND_COLOR)
    for i, (model_name, folder) in enumerate(MODELS):
        plot_model(panels[i], model_name, folder)

    figure.tight_layout(h_pad=3)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(OUTPUT, dpi=110, facecolor=BACKGROUND_COLOR)
    print(f"Training curves saved -> {OUTPUT}")


if __name__ == "__main__":
    main()
