import os
import cv2
import numpy as np
import matplotlib.pyplot as plt
import argparse
import shutil
from tqdm import tqdm

# =============================================================================
# Configuration
# =============================================================================
IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff")

# =============================================================================
# Utility
# =============================================================================
def ensure_dirs(base):
    os.makedirs(base, exist_ok=True)
    for sub in ("adjusted", "results", "histograms", "cdf", "mapping"):
        os.makedirs(os.path.join(base, sub), exist_ok=True)

def list_images(dir_path):
    if not os.path.exists(dir_path): return []
    return [os.path.join(dir_path, f) for f in sorted(os.listdir(dir_path))
            if os.path.splitext(f.lower())[1] in IMAGE_EXTS]

def read_image(path):
    img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if img is None: raise FileNotFoundError(f"Cannot read: {path}")
    if img.ndim == 3 and img.shape[2] == 4: img = img[:, :, :3]
    return img

# =============================================================================
# Histogram Functions
# =============================================================================
def compute_histogram(ch): return cv2.calcHist([ch], [0], None, [256], [0, 256]).ravel()

def compute_cdf(hist):
    cdf = hist.cumsum().astype(np.float64)
    return cdf / cdf[-1] if cdf[-1] > 0 else np.zeros_like(cdf)

def compute_mapping(ch):
    hist = compute_histogram(ch)
    cdf = compute_cdf(hist)
    return np.floor(cdf * 255).astype(np.uint8), hist, cdf

def apply_mapping(ch, m): return m[ch]

# =============================================================================
# Equalization
# =============================================================================
def equalize_rgb(img):
    channels = cv2.split(img)[::-1]
    results, mappings, hists_orig, cdfs_orig = [], [], [], []
    for ch in channels:
        m, h, c = compute_mapping(ch)
        results.append(apply_mapping(ch, m))
        mappings.append(m)
        hists_orig.append(h)
        cdfs_orig.append(c)
    eq_img = cv2.merge(results[::-1])
    hists_eq = [compute_histogram(ch) for ch in results]
    cdfs_eq = [compute_cdf(h) for h in hists_eq]
    return eq_img, {
        "type": "rgb",
        "mappings": mappings,
        "hists_orig": hists_orig, "hists_eq": hists_eq,
        "cdfs_orig": cdfs_orig,   "cdfs_eq": cdfs_eq
    }

def equalize_gray(img):
    mapping, hist_orig, cdf_orig = compute_mapping(img)
    eq_img = apply_mapping(img, mapping)
    hist_eq = compute_histogram(eq_img)
    cdf_eq = compute_cdf(hist_eq)
    return eq_img, {
        "type": "gray",
        "mapping": mapping,
        "hist_orig": hist_orig, "hist_eq": hist_eq,
        "cdf_orig": cdf_orig,   "cdf_eq": cdf_eq
    }

def dispatch_equalization(img, path=""):
    is_gray = img.ndim == 2
    if is_gray:
        print(f"[INFO] {os.path.basename(path)} → Grayscale detected")
        return equalize_gray(img)
    return equalize_rgb(img)

# =============================================================================
# Save Individual Plots (Histogram, CDF, Mapping)
# =============================================================================
def save_plot(data_list, path, title, ylabel, colors, labels=None):
    plt.figure(figsize=(7.2, 4.5))
    if isinstance(data_list, list) and len(data_list) > 1:
        for data, c, l in zip(data_list, colors, labels or [""]*len(data_list)):
            plt.plot(data, color=c, label=l, linewidth=1.9)
    else:
        data = data_list[0] if isinstance(data_list, list) else data_list
        c = colors[0] if isinstance(colors, list) else colors
        l = labels[0] if labels and isinstance(labels, list) else "Channel"
        plt.plot(data, color=c, label=l, linewidth=1.9)
    plt.title(title, fontsize=12, fontweight='bold', pad=12)
    plt.xlabel("Intensity Level")
    plt.ylabel(ylabel)
    plt.xlim(0, 255)
    if "CDF" in ylabel: plt.ylim(0, 1)
    if "Mapping" in ylabel: plt.ylim(0, 255)
    plt.grid(alpha=0.28)
    plt.legend(loc='best', framealpha=0.9, fancybox=False)
    plt.tight_layout()
    plt.savefig(path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()

# =============================================================================
# Final Figure + Save ALL Plots (CDFs Fully Saved!)
# =============================================================================
def save_final_figure(img_orig, img_eq, info, name, output_dir):
    is_gray = info["type"] == "gray"
    base = output_dir

    if is_gray:
        fig = plt.figure(figsize=(16, 12))
        gs = fig.add_gridspec(3, 3, hspace=0.4, wspace=0.3)

        ax = fig.add_subplot(gs[0, 0])
        ax.imshow(img_orig, cmap='gray'); ax.axis('off'); ax.set_title("Original Image", fontsize=13, fontweight='bold')

        ax = fig.add_subplot(gs[0, 1])
        ax.plot(info["hist_orig"], '#2E86C1', linewidth=1.0)
        ax.set_title("Original Histogram"); ax.grid(alpha=0.3)

        ax = fig.add_subplot(gs[0, 2])
        ax.plot(info["cdf_orig"], '#2E86C1', linewidth=1.8)
        ax.set_title("Original CDF"); ax.set_ylim(0,1); ax.grid(alpha=0.3)

        ax = fig.add_subplot(gs[1, 0])
        ax.imshow(img_eq, cmap='gray'); ax.axis('off'); ax.set_title("Equalized Image", fontsize=13, fontweight='bold')

        ax = fig.add_subplot(gs[1, 1])
        ax.plot(info["hist_eq"], '#E74C3C', linewidth=1.0)
        ax.set_title("Equalized Histogram"); ax.grid(alpha=0.3)

        ax = fig.add_subplot(gs[1, 2])
        ax.plot(info["cdf_eq"], '#E74C3C', linewidth=1.8)
        ax.set_title("Equalized CDF"); ax.set_ylim(0,1); ax.grid(alpha=0.3)

        ax = fig.add_subplot(gs[2, :])
        ax.plot(info["mapping"], '#9B59B6', linewidth=2.8, label="Mapping Function")
        ax.plot([0,255],[0,255], 'k--', linewidth=1.5, alpha=0.7, label="y = x")
        ax.set_title("Gray — Mapping Function", fontsize=14, fontweight='bold')
        ax.set_xlim(0,255); ax.set_ylim(0,255)
        ax.set_xlabel("Input Intensity"); ax.set_ylabel("Output Intensity")
        ax.legend(loc='best', framealpha=0.9, fancybox=False)
        ax.grid(alpha=0.35)

        fig.suptitle(f"{name} — Histogram Equalization (Grayscale)", fontsize=16, fontweight='bold', y=0.96)

        # Save individual plots for Grayscale
        save_plot(info["hist_eq"], os.path.join(base, "histograms", f"{name}_hist_eq_gray.png"),
                  f"{name} | Equalized Histogram", "Frequency", "#E74C3C", ["Gray"])
        save_plot(info["cdf_orig"], os.path.join(base, "cdf", f"{name}_cdf_orig_gray.png"),
                  f"{name} | Original CDF", "Cumulative Probability", "#2E86C1", ["Gray"])
        save_plot(info["cdf_eq"], os.path.join(base, "cdf", f"{name}_cdf_eq_gray.png"),
                  f"{name} | Equalized CDF", "Cumulative Probability", "#E74C3C", ["Gray"])
        save_plot(info["mapping"], os.path.join(base, "mapping", f"{name}_map_gray.png"),
                  f"{name} | Mapping Function", "Output Intensity", "#9B59B6", ["Gray"])

    else:
        colors = ['#FF0000', '#00FF00', '#0000FF']
        labels = ['Red', 'Green', 'Blue']

        fig = plt.figure(figsize=(18, 23))
        gs = fig.add_gridspec(5, 3, hspace=0.42, wspace=0.35)

        # Original
        ax = fig.add_subplot(gs[0, 0])
        ax.imshow(cv2.cvtColor(img_orig, cv2.COLOR_BGR2RGB)); ax.axis('off')
        ax.set_title("Original Image", fontsize=14, fontweight='bold')

        ax = fig.add_subplot(gs[0, 1])
        for i in range(3):
            ax.plot(info["hists_orig"][i], color=colors[i], label=labels[i], linewidth=0.8, alpha=0.65)
        ax.set_title("Original Histogram")
        ax.legend(loc='best', framealpha=0.9, fancybox=False)
        ax.grid(alpha=0.3)

        ax = fig.add_subplot(gs[0, 2])
        for i in range(3):
            ax.plot(info["cdfs_orig"][i], color=colors[i], linewidth=1.8)
        ax.set_title("Original CDF"); ax.set_ylim(0,1); ax.grid(alpha=0.3)

        # Equalized
        ax = fig.add_subplot(gs[1, 0])
        ax.imshow(cv2.cvtColor(img_eq, cv2.COLOR_BGR2RGB)); ax.axis('off')
        ax.set_title("Equalized Image (RGB)", fontsize=14, fontweight='bold')

        ax = fig.add_subplot(gs[1, 1])
        for i in range(3):
            ax.plot(info["hists_eq"][i], color=colors[i], label=labels[i], linewidth=0.8, alpha=0.65)
        ax.set_title("Equalized Histogram")
        ax.legend(loc='best', framealpha=0.9, fancybox=False)
        ax.grid(alpha=0.3)

        ax = fig.add_subplot(gs[1, 2])
        for i in range(3):
            ax.plot(info["cdfs_eq"][i], color=colors[i], linewidth=1.8)
        ax.set_title("Equalized CDF"); ax.set_ylim(0,1); ax.grid(alpha=0.3)

        # Per-channel Histograms
        for i in range(3):
            ax = fig.add_subplot(gs[2, i])
            ax.plot(info["hists_eq"][i], color=colors[i], linewidth=0.8)
            ax.set_title(f"{labels[i]} — Equalized Histogram"); ax.grid(alpha=0.3)

        # Per-channel Mapping
        for i in range(3):
            ax = fig.add_subplot(gs[3, i])
            ax.plot(info["mappings"][i], color=colors[i], linewidth=2.1)
            ax.plot([0,255],[0,255], 'k--', lw=1.2, alpha=0.7)
            ax.set_title(f"{labels[i]} — Mapping Function"); ax.set_ylim(0,255); ax.grid(alpha=0.3)

        # Combined Mapping
        ax = fig.add_subplot(gs[4, 1])
        for i in range(3):
            ax.plot(info["mappings"][i], color=colors[i], label=labels[i], linewidth=1.9, alpha=0.9)
        avg = np.mean(info["mappings"], axis=0)
        ax.plot(avg, color='#9B59B6', linewidth=3.0, label='Average', alpha=0.95)
        ax.plot([0,255],[0,255], 'k--', lw=1.3, label='y = x')
        ax.set_title("Combined Mapping Functions", fontsize=13, fontweight='bold')
        ax.set_xlabel("Input"); ax.set_ylabel("Output")
        ax.legend(loc='best', framealpha=0.9, fancybox=False)
        ax.grid(alpha=0.35)

        for pos in [(4,0), (4,2)]:
            fig.add_subplot(gs[pos]).axis('off')

        fig.suptitle(f"{name} — Independent RGB Histogram Equalization", fontsize=16, fontweight='bold', y=0.96)

        # Save ALL individual plots for RGB (including CDFs!)
        for i, label in enumerate(labels):
            c = colors[i]
            save_plot(info["hists_eq"][i], os.path.join(base, "histograms", f"{name}_hist_eq_{label.lower()}.png"),
                      f"{name} | {label} — Equalized Histogram", "Frequency", c, [label])
            save_plot(info["cdfs_orig"][i], os.path.join(base, "cdf", f"{name}_cdf_orig_{label.lower()}.png"),
                      f"{name} | Original CDF — {label}", "Cumulative Probability", c, [label])
            save_plot(info["cdfs_eq"][i], os.path.join(base, "cdf", f"{name}_cdf_eq_{label.lower()}.png"),
                      f"{name} | Equalized CDF — {label}", "Cumulative Probability", c, [label])
            save_plot(info["mappings"][i], os.path.join(base, "mapping", f"{name}_map_{label.lower()}.png"),
                      f"{name} | {label} — Mapping Function", "Output Intensity", c, [label])

    # Save final result figure
    path = os.path.join(output_dir, "results", f"{name}_result.png")
    plt.savefig(path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"[RESULT] Saved: {path}")

# =============================================================================
# Main
# =============================================================================
def main():
    parser = argparse.ArgumentParser(description="Professional Histogram Equalization")
    parser.add_argument("--input", "-i", type=str, default="input", help="Input folder")
    parser.add_argument("--output", "-o", type=str, default="output", help="Output folder")
    args = parser.parse_args()

    output_dir = os.path.abspath(args.output)
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    ensure_dirs(output_dir)

    images = list_images(args.input)
    if not images:
        print("No images found in input folder!")
        return

    print(f"Found {len(images)} images. Starting processing...")
    for path in tqdm(images, desc="Processing", unit="img"):
        name = os.path.splitext(os.path.basename(path))[0]
        try:
            img = read_image(path)
            eq_img, info = dispatch_equalization(img, path)
            cv2.imwrite(os.path.join(output_dir, "adjusted", f"{name}_eq.png"), eq_img)
            save_final_figure(img, eq_img, info, name, output_dir)
        except Exception as e:
            print(f"[ERROR] {name}: {e}")

    print(f"\nCOMPLETED! All results saved in:\n→ {output_dir}\n→ cdf folder is now FULL!")

if __name__ == "__main__":
    main()