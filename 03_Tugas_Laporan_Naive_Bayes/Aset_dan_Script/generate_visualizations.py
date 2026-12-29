import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Arrow

# Set font family and style
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 10

def generate_concept_diagram():
    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=300)
    ax.axis('off')

    # Title
    ax.text(0.5, 0.94, 'Struktur Matematis dan Alur Kerja Teorema Bayes ke Naive Bayes', 
            ha='center', va='center', fontsize=14, fontweight='bold', color='#1a2a3a')

    # Main Bayes Formula Box
    formula_box = FancyBboxPatch((0.15, 0.65), 0.70, 0.20, boxstyle="round,pad=0.03", 
                                 edgecolor='#2b5797', facecolor='#f0f4fa', linewidth=2)
    ax.add_patch(formula_box)

    formula_text = r"$P(C \mid X) = \frac{P(X \mid C) \cdot P(C)}{P(X)}$"
    ax.text(0.5, 0.75, formula_text, ha='center', va='center', fontsize=22, color='#1e3d59')

    # Component annotations below formula
    components = [
        ("Posterior Probability\nP(C|X)", "Probabilitas kelas C setelah\nmelihat fitur data X", 0.18, 0.42, '#2e7d32', '#e8f5e9'),
        ("Likelihood\nP(X|C)", "Kemungkinan munculnya\nfitur X jika kelasnya C", 0.40, 0.42, '#d84315', '#fbe9e7'),
        ("Prior Probability\nP(C)", "Probabilitas dasar kelas C\nsebelum ada data fitur", 0.62, 0.42, '#0277bd', '#e1f5fe'),
        ("Evidence\nP(X)", "Konstanta normalisasi total\nprobabilitas seluruh kelas", 0.84, 0.42, '#6a1b9a', '#f3e5f5'),
    ]

    for title, desc, x, y, border_col, bg_col in components:
        box = FancyBboxPatch((x - 0.10, y - 0.12), 0.20, 0.24, boxstyle="round,pad=0.02",
                             edgecolor=border_col, facecolor=bg_col, linewidth=1.5)
        ax.add_patch(box)
        ax.text(x, y + 0.05, title, ha='center', va='center', fontsize=9.5, fontweight='bold', color=border_col)
        ax.text(x, y - 0.04, desc, ha='center', va='center', fontsize=8, color='#333333')

    # Naive Bayes Assumption Box at the bottom
    nb_box = FancyBboxPatch((0.08, 0.06), 0.84, 0.18, boxstyle="round,pad=0.03",
                            edgecolor='#c67d00', facecolor='#fff9e6', linewidth=1.8)
    ax.add_patch(nb_box)

    ax.text(0.5, 0.19, "Inti Asumsi 'Naif' (Conditional Independence Assumption):", 
            ha='center', va='center', fontsize=11, fontweight='bold', color='#8a5300')
    
    nb_eq = r"$P(X \mid C) = P(x_1 \mid C) \times P(x_2 \mid C) \times \dots \times P(x_n \mid C) = \prod_{i=1}^{n} P(x_i \mid C)$"
    ax.text(0.5, 0.13, nb_eq, ha='center', va='center', fontsize=13, color='#8a5300')

    map_rule = r"Aturan Keputusan MAP: $\hat{y} = \arg\max_{c \in C} P(C=c) \prod_{i=1}^{n} P(x_i \mid C=c)$"
    ax.text(0.5, 0.075, map_rule, ha='center', va='center', fontsize=11, fontweight='bold', color='#1a2a3a')

    plt.tight_layout()
    plt.savefig('visualisasi_konsep_bayes.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("visualisasi_konsep_bayes.png created successfully.")

def generate_gaussian_nb_plot():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5), dpi=300)

    # Subplot 1: 1D Gaussian Likelihood & Decision Boundary
    np.random.seed(42)
    x = np.linspace(-3, 10, 500)
    
    mu0, sigma0 = 1.8, 1.2
    mu1, sigma1 = 5.2, 1.4

    # Gaussian PDFs
    pdf0 = (1.0 / (np.sqrt(2 * np.pi) * sigma0)) * np.exp(-0.5 * ((x - mu0) / sigma0) ** 2)
    pdf1 = (1.0 / (np.sqrt(2 * np.pi) * sigma1)) * np.exp(-0.5 * ((x - mu1) / sigma1) ** 2)

    # Plot curves
    ax1.plot(x, pdf0, label='Kelas 0: $P(x \mid C_0)$ ~ $\mathcal{N}(1.8, 1.2^2)$', color='#1f77b4', linewidth=2.5)
    ax1.fill_between(x, pdf0, alpha=0.25, color='#1f77b4')

    ax1.plot(x, pdf1, label='Kelas 1: $P(x \mid C_1)$ ~ $\mathcal{N}(5.2, 1.4^2)$', color='#d62728', linewidth=2.5)
    ax1.fill_between(x, pdf1, alpha=0.25, color='#d62728')

    # Intersection point (Decision Boundary)
    # Solve pdf0 = pdf1 approximately
    diff = np.abs(pdf0 - pdf1)
    boundary_idx = np.argmin(diff[np.logical_and(x > mu0, x < mu1)])
    boundary_x = x[np.logical_and(x > mu0, x < mu1)][boundary_idx]

    ax1.axvline(boundary_x, color='#2ca02c', linestyle='--', linewidth=2, label=f'Decision Boundary ($x \\approx {boundary_x:.2f}$)')
    ax1.text(boundary_x + 0.15, 0.28, f'Titik Keputusan\n$x = {boundary_x:.2f}$', color='#2ca02c', fontweight='bold', fontsize=9.5)

    ax1.set_title('(A) Estimasi Densitas Fitur 1D (Gaussian PDF)', fontsize=12, fontweight='bold', pad=10)
    ax1.set_xlabel('Nilai Fitur ($x$)', fontsize=11)
    ax1.set_ylabel('Densitas Probabilitas / Likelihood', fontsize=11)
    ax1.grid(True, linestyle=':', alpha=0.6)
    ax1.legend(loc='upper right', fontsize=9)

    # Subplot 2: 2D Synthetic Classification & Decision Boundary
    n_pts = 60
    # Class 0: centered around [2, 3]
    x0_1 = np.random.normal(2.5, 0.9, n_pts)
    x0_2 = np.random.normal(3.0, 0.9, n_pts)
    # Class 1: centered around [6, 6]
    x1_1 = np.random.normal(6.0, 1.0, n_pts)
    x1_2 = np.random.normal(5.8, 1.0, n_pts)

    # Grid for contour
    gx = np.linspace(0, 9, 200)
    gy = np.linspace(0, 9, 200)
    GX, GY = np.meshgrid(gx, gy)

    # Means and variances fitted on data
    m0 = np.array([np.mean(x0_1), np.mean(x0_2)])
    v0 = np.array([np.var(x0_1), np.var(x0_2)])
    m1 = np.array([np.mean(x1_1), np.mean(x1_2)])
    v1 = np.array([np.var(x1_1), np.var(x1_2)])

    # Naive Bayes assumption: product of independent 1D Gaussians
    def log_likelihood(X, Y, m, v):
        ll_x = -0.5 * np.log(2 * np.pi * v[0]) - 0.5 * ((X - m[0])**2) / v[0]
        ll_y = -0.5 * np.log(2 * np.pi * v[1]) - 0.5 * ((Y - m[1])**2) / v[1]
        return ll_x + ll_y

    # Assuming equal prior P(C0) = P(C1) = 0.5
    ll0 = log_likelihood(GX, GY, m0, v0)
    ll1 = log_likelihood(GX, GY, m1, v1)
    decision_diff = ll1 - ll0

    # Decision boundary where ll1 = ll0 (decision_diff = 0)
    ax2.contourf(GX, GY, decision_diff, levels=[-100, 0, 100], alpha=0.15, colors=['#1f77b4', '#d62728'])
    contour = ax2.contour(GX, GY, decision_diff, levels=[0], colors=['#2ca02c'], linewidths=2.5, linestyles='--')

    # Scatter points
    ax2.scatter(x0_1, x0_2, color='#1f77b4', edgecolors='k', s=45, alpha=0.85, label='Sampel Kelas 0')
    ax2.scatter(x1_1, x1_2, color='#d62728', edgecolors='k', s=45, alpha=0.85, label='Sampel Kelas 1')

    # Plot means
    ax2.scatter([m0[0]], [m0[1]], color='navy', marker='X', s=130, edgecolors='white', label=r'Mean $\mu_0$')
    ax2.scatter([m1[0]], [m1[1]], color='darkred', marker='X', s=130, edgecolors='white', label=r'Mean $\mu_1$')

    ax2.set_title('(B) Decision Boundary 2D Gaussian Naive Bayes', fontsize=12, fontweight='bold', pad=10)
    ax2.set_xlabel('Fitur $X_1$', fontsize=11)
    ax2.set_ylabel('Fitur $X_2$', fontsize=11)
    ax2.grid(True, linestyle=':', alpha=0.6)
    ax2.legend(loc='lower right', fontsize=8.5)

    plt.tight_layout()
    plt.savefig('visualisasi_gaussian_nb.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("visualisasi_gaussian_nb.png created successfully.")

if __name__ == '__main__':
    generate_concept_diagram()
    generate_gaussian_nb_plot()
