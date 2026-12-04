"""
plot_training_curves.py — Plot CatBoost training curves from catboost_info/ logs.

CatBoost writes a training log to catboost_info/ in the directory the training
was started from, and each run overwrites the previous one. The committed logs are:
  - backend/catboost_info/                         -> 6-feature model (100 iterations)
  - backend/ml_exploratory_analysis/catboost_info/ -> base model (300 iterations)
(Their last validation row matches the model's validation metrics in
results/model_comparison.json.)

For each model, two panels:
  - Log loss per iteration, train vs validation (a widening gap means overfitting).
  - Validation AUC per iteration (CatBoost does not compute AUC on the train set).

Export: docs/images/ml/training_curves.png

Run from the backend/ directory:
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
    """Apply the common look to one chart panel.

    Args:
        panel: Matplotlib axes to draw on.
        title: Title of the panel.
        ylabel: Label of the y axis.
    """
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


def label_line_end(panel, training_log, column, color, series_name, vertical_offset=0):
    """Label a line at its last point with the series name and final value.
    vertical_offset shifts the label vertically (points) so close labels don't overlap.

    Args:
        panel: Matplotlib axes to draw on.
        training_log: Training log.
        column: Column of the log drawn as the line.
        color: Line or point color.
        series_name: Series name.
        vertical_offset: Vertical shift of the label in points.
    """
    last_iteration, last_value = training_log["iter"].iloc[-1], training_log[column].iloc[-1]
    panel.plot(last_iteration, last_value, "o", color=color, markersize=5, markeredgecolor=BACKGROUND_COLOR, markeredgewidth=1.5)
    panel.annotate(f"{series_name} {last_value:.3f}", (last_iteration, last_value), xytext=(6, vertical_offset), textcoords="offset points",
                va="center", fontsize=8, color=LABEL_COLOR)


def read_log(folder, file_name):
    """Read one CatBoost training log.

    Args:
        folder: Folder with the log.
        file_name: File name of the log.
    """
    return pd.read_csv(folder / file_name, sep="\t")


def is_close(train_end, validation_end):
    """Tell whether two final values are so close that their labels would overlap.

    Args:
        train_end: Final value of the train line.
        validation_end: Final value of the validation line.
    """
    return abs(train_end - validation_end) < 0.01


def label_offsets(train_end, validation_end):
    """Vertical offsets of the two end labels, spread apart when the final values are close.

    Args:
        train_end: Final value of the train line.
        validation_end: Final value of the validation line.
    """
    label_gap = 6 if is_close(train_end, validation_end) else 0
    return (label_gap, -label_gap) if train_end > validation_end else (-label_gap, label_gap)


def label_loss_ends(panel, train_log, validation_log):
    """Label the last point of the train and validation log loss lines.

    Args:
        panel: Matplotlib axes to draw on.
        train_log: Training log of the train set.
        validation_log: Training log of the validation set.
    """
    train_offset, validation_offset = label_offsets(train_log["Logloss"].iloc[-1], validation_log["Logloss"].iloc[-1])
    label_line_end(panel, train_log, "Logloss", TRAIN_COLOR, "Train", train_offset)
    label_line_end(panel, validation_log, "Logloss", VALIDATION_COLOR, "Validation", validation_offset)


def plot_loss(panel, model_name, train_log, validation_log):
    """Log loss: train vs validation.

    Args:
        panel: Matplotlib axes to draw on.
        model_name: Display name of the model.
        train_log: Training log of the train set.
        validation_log: Training log of the validation set.
    """
    panel.plot(train_log["iter"], train_log["Logloss"], color=TRAIN_COLOR, linewidth=2, label="Train")
    panel.plot(validation_log["iter"], validation_log["Logloss"], color=VALIDATION_COLOR, linewidth=2, label="Validation")
    label_loss_ends(panel, train_log, validation_log)
    style_panel(panel, f"{model_name}: log loss (lower is better)", "Log loss")
    panel.legend(frameon=False, fontsize=8, labelcolor=LABEL_COLOR, loc="upper right")


def mark_best_auc(panel, validation_log):
    """Mark the iteration with the highest validation AUC.

    Args:
        panel: Matplotlib axes to draw on.
        validation_log: Training log of the validation set.
    """
    best_iteration = validation_log.loc[validation_log["AUC"].idxmax()]
    panel.plot(best_iteration["iter"], best_iteration["AUC"], "o", color=VALIDATION_COLOR, markersize=5,
            markeredgecolor=BACKGROUND_COLOR, markeredgewidth=1.5)
    panel.annotate(f"best {best_iteration['AUC']:.3f} (iter {int(best_iteration['iter'])})", (best_iteration["iter"], best_iteration["AUC"]),
                xytext=(0, 8), textcoords="offset points", ha="center", fontsize=8, color=LABEL_COLOR)


def plot_auc(panel, model_name, validation_log):
    """AUC: validation only.

    Args:
        panel: Matplotlib axes to draw on.
        model_name: Display name of the model.
        validation_log: Training log of the validation set.
    """
    panel.plot(validation_log["iter"], validation_log["AUC"], color=VALIDATION_COLOR, linewidth=2)
    mark_best_auc(panel, validation_log)
    label_line_end(panel, validation_log, "AUC", VALIDATION_COLOR, "final")
    style_panel(panel, f"{model_name}: validation AUC (higher is better)", "AUC")


def leave_room_for_labels(panel, validation_log):
    """Extend the x axis so the end labels fit.

    Args:
        panel: Matplotlib axes to draw on.
        validation_log: Training log of the validation set.
    """
    panel.set_xlim(0, validation_log["iter"].iloc[-1] * 1.18)


def plot_model(panels, model_name, folder):
    """Draw both panels of one model.

    Args:
        panels: The log loss and AUC axes of the model.
        model_name: Display name of the model.
        folder: Folder with the CatBoost training logs.
    """
    train_log, validation_log = read_log(folder, "learn_error.tsv"), read_log(folder, "test_error.tsv")
    loss_panel, auc_panel = panels
    plot_loss(loss_panel, model_name, train_log, validation_log)
    plot_auc(auc_panel, model_name, validation_log)
    for panel in panels:
        leave_room_for_labels(panel, validation_log)


def save_figure(figure):
    """Save the figure to docs/images/ml/training_curves.png.

    Args:
        figure: Matplotlib figure.
    """
    figure.tight_layout(h_pad=3)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(OUTPUT, dpi=110, facecolor=BACKGROUND_COLOR)
    print(f"Training curves saved -> {OUTPUT}")


def main():
    """Draw the training curves of all models."""
    figure, panels = plt.subplots(len(MODELS), 2, figsize=(12, 4.2 * len(MODELS)), facecolor=BACKGROUND_COLOR)
    for model_index, (model_name, folder) in enumerate(MODELS):
        plot_model(panels[model_index], model_name, folder)
    save_figure(figure)


if __name__ == "__main__":
    main()
