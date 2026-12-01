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
    AXIS, BACKEND_DIR, DOCS_DIR, GRID, INK, INK_2, ML_DIR, MUTED, SURFACE, TRAIN_COLOR, VALIDATION_COLOR,
)

OUTPUT = Path(DOCS_DIR) / "images" / "ml" / "training_curves.png"

MODELS = [
    ("6-feature model (used by the API)", Path(BACKEND_DIR) / "catboost_info"),
    ("Base model (25 features)", Path(ML_DIR) / "catboost_info"),
]


def style(ax, title, ylabel):
    """Apply the common look to one chart panel.

    Args:
        ax: Matplotlib axes to draw on.
        title: Title of the panel.
        ylabel: Label of the y axis.
    """
    ax.set_facecolor(SURFACE)
    ax.set_title(title, loc="left", fontsize=11, color=INK, pad=10)
    ax.set_xlabel("Iteration", fontsize=9, color=MUTED)
    ax.set_ylabel(ylabel, fontsize=9, color=MUTED)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)
    ax.tick_params(colors=MUTED, labelsize=8, length=0)


def end_label(ax, df, column, color, text, dy=0):
    """Label a line at its last point with the series name and final value.
    dy shifts the label vertically (points) so close labels don't overlap.

    Args:
        ax: Matplotlib axes to draw on.
        df: Training log.
        column: Column of the log drawn as the line.
        color: Line or point color.
        text: Series name.
        dy: Vertical shift of the label in points.
    """
    x, y = df["iter"].iloc[-1], df[column].iloc[-1]
    ax.plot(x, y, "o", color=color, markersize=5, markeredgecolor=SURFACE, markeredgewidth=1.5)
    ax.annotate(f"{text} {y:.3f}", (x, y), xytext=(6, dy), textcoords="offset points",
                va="center", fontsize=8, color=INK_2)


def read_log(folder, name):
    """Read one CatBoost training log.

    Args:
        folder: Folder with the log.
        name: File name of the log.
    """
    return pd.read_csv(folder / name, sep="\t")


def is_close(train_end, val_end):
    """Tell whether two final values are so close that their labels would overlap.

    Args:
        train_end: Final value of the train line.
        val_end: Final value of the validation line.
    """
    return abs(train_end - val_end) < 0.01


def label_offsets(train_end, val_end):
    """Vertical offsets of the two end labels, spread apart when the final values are close.

    Args:
        train_end: Final value of the train line.
        val_end: Final value of the validation line.
    """
    spread = 6 if is_close(train_end, val_end) else 0
    return (spread, -spread) if train_end > val_end else (-spread, spread)


def label_loss_ends(ax, learn, test):
    """Label the last point of the train and validation log loss lines.

    Args:
        ax: Matplotlib axes to draw on.
        learn: Training log of the train set.
        test: Training log of the validation set.
    """
    train_dy, val_dy = label_offsets(learn["Logloss"].iloc[-1], test["Logloss"].iloc[-1])
    end_label(ax, learn, "Logloss", TRAIN_COLOR, "Train", train_dy)
    end_label(ax, test, "Logloss", VALIDATION_COLOR, "Validation", val_dy)


def plot_loss(ax, name, learn, test):
    """Log loss: train vs validation.

    Args:
        ax: Matplotlib axes to draw on.
        name: Display name of the model.
        learn: Training log of the train set.
        test: Training log of the validation set.
    """
    ax.plot(learn["iter"], learn["Logloss"], color=TRAIN_COLOR, linewidth=2, label="Train")
    ax.plot(test["iter"], test["Logloss"], color=VALIDATION_COLOR, linewidth=2, label="Validation")
    label_loss_ends(ax, learn, test)
    style(ax, f"{name}: log loss (lower is better)", "Log loss")
    ax.legend(frameon=False, fontsize=8, labelcolor=INK_2, loc="upper right")


def mark_best_auc(ax, test):
    """Mark the iteration with the highest validation AUC.

    Args:
        ax: Matplotlib axes to draw on.
        test: Training log of the validation set.
    """
    best = test.loc[test["AUC"].idxmax()]
    ax.plot(best["iter"], best["AUC"], "o", color=VALIDATION_COLOR, markersize=5,
            markeredgecolor=SURFACE, markeredgewidth=1.5)
    ax.annotate(f"best {best['AUC']:.3f} (iter {int(best['iter'])})", (best["iter"], best["AUC"]),
                xytext=(0, 8), textcoords="offset points", ha="center", fontsize=8, color=INK_2)


def plot_auc(ax, name, test):
    """AUC: validation only.

    Args:
        ax: Matplotlib axes to draw on.
        name: Display name of the model.
        test: Training log of the validation set.
    """
    ax.plot(test["iter"], test["AUC"], color=VALIDATION_COLOR, linewidth=2)
    mark_best_auc(ax, test)
    end_label(ax, test, "AUC", VALIDATION_COLOR, "final")
    style(ax, f"{name}: validation AUC (higher is better)", "AUC")


def leave_room_for_labels(ax, test):
    """Extend the x axis so the end labels fit.

    Args:
        ax: Matplotlib axes to draw on.
        test: Training log of the validation set.
    """
    ax.set_xlim(0, test["iter"].iloc[-1] * 1.18)


def plot_model(axes, name, folder):
    """Draw both panels of one model.

    Args:
        axes: The log loss and AUC axes of the model.
        name: Display name of the model.
        folder: Folder with the CatBoost training logs.
    """
    learn, test = read_log(folder, "learn_error.tsv"), read_log(folder, "test_error.tsv")
    loss_ax, auc_ax = axes
    plot_loss(loss_ax, name, learn, test)
    plot_auc(auc_ax, name, test)
    for ax in axes:
        leave_room_for_labels(ax, test)


def save_figure(fig):
    """Save the figure to docs/images/ml/training_curves.png.

    Args:
        fig: Matplotlib figure.
    """
    fig.tight_layout(h_pad=3)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT, dpi=110, facecolor=SURFACE)
    print(f"Training curves saved -> {OUTPUT}")


def main():
    """Draw the training curves of all models."""
    fig, axes = plt.subplots(len(MODELS), 2, figsize=(12, 4.2 * len(MODELS)), facecolor=SURFACE)
    for row, (name, folder) in enumerate(MODELS):
        plot_model(axes[row], name, folder)
    save_figure(fig)


if __name__ == "__main__":
    main()
