"""Render the thesis equations as local, high-resolution transparent assets.

The manifest retains editable LaTeX source and the corresponding source text.
The PNGs can be placed with ``fit=contain``. Their dimensions are intrinsic.
Only local cached libraries are used. No package installation is required.
"""

import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
LOCAL_DEPS = Path("C:/Users/S/AppData/Local/Temp/kltn-docx-deps-20261025")
if LOCAL_DEPS.is_dir():
    sys.path.insert(0, str(LOCAL_DEPS))
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "mplconfig"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image


EQUATIONS = {
    26: [
        r"$O_d=\{(v_o,s_o,e_o)\},\qquad 0\leq s_o\leq e_o<T_d$",
    ],
    27: [
        r"$t_o=\dfrac{s_o+e_o}{2T_d}$",
        r"$r_o=\min\{m-1,\lfloor mt_o\rfloor\},\qquad m=3$",
    ],
    29: [
        r"$g_{dj}=\log(1+h_{dj})\,\log\!\left(\dfrac{D}{\mathrm{df}_j}\right)$",
        r"$\widehat{g}_d=\dfrac{g_d}{\Vert g_d\Vert_2},\qquad \Vert g_d\Vert_2>0$",
    ],
    30: [
        r"$W_{ij}=\exp\!\left[-\dfrac{\Delta_{ij}^{\,2}}{\sigma_i\sigma_j}\right]$",
        r"$W\leftarrow\dfrac{W}{D^{-1}\!\sum_{ij}W_{ij}},\qquad W_{ii}=0$",
    ],
    32: [
        r"$L_{\mathrm{sym}}=I-D_{\delta}^{-1/2}\,W\,D_{\delta}^{-1/2}$",
        r"$Y=D_{\delta}^{-1/2}U,\qquad y_{dk}=\dfrac{u_{dk}}{\sqrt{\delta_d}}$",
    ],
    33: [
        r"$X\in\mathbb{N}_0^{D\times4V},\qquad\Theta\in\mathbb{R}_{+}^{D\times K},\qquad\Phi\in\mathbb{R}_{+}^{K\times4V}$",
    ],
    34: [
        r"$\mathcal{J}=\sum_{dw}x_{dw}\log\!\left(\sum_k\theta_{dk}\phi_{kw}\right)$",
        r"$\qquad+a\sum_{dk}\log\theta_{dk}+b\sum_{kw}\log\phi_{kw}-\lambda\,\mathrm{tr}(\Theta^{\mathsf{T}}L\Theta)$",
    ],
    35: [
        r"$r_{dwk}=\dfrac{\theta_{dk}\phi_{kw}}{\sum_{\ell}\theta_{d\ell}\phi_{\ell w}}$",
        r"$\phi_{kw}\leftarrow\dfrac{n_{kw}+b}{\sum_u n_{ku}+Fb}$",
    ],
    36: [
        r"$\gamma\theta_k^2+(\nu-c_k)\theta_k-A_k=0$",
        r"$\sum_k\theta_k(\nu)=1$",
        r"$\nu\in\left[\min_k c_k-\gamma-\sum_k A_k,\ \max_k c_k+\sum_k A_k\right]$",
    ],
    38: [
        r"$\mathcal{O}\!\left(I\left[n_xK+KF+S(EK+DKB)\right]\right)$",
    ],
}


def main():
    assets = ROOT / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    source = json.loads((ROOT.parent / "full_v2/content.json").read_text(encoding="utf-8"))
    equations = {int(row["n"]): row["equations"] for row in source if row.get("equations")}
    assert set(equations) == set(EQUATIONS), "An equation-bearing slide was omitted"
    plt.rcParams.update({
        "font.family": "Arial",
        "mathtext.fontset": "dejavusans",
        "text.color": "#192D40",
        "savefig.transparent": True,
    })
    manifest = []
    for slide_number, formulas in EQUATIONS.items():
        assert len(formulas) == len(equations[slide_number])
        for equation_index, latex in enumerate(formulas, 1):
            output = assets / f"eq-{slide_number}-{equation_index}.png"
            fig = plt.figure(figsize=(15, 1.3), dpi=250)
            fig.patch.set_alpha(0)
            fig.text(0.01, 0.5, latex, fontsize=30, va="center", ha="left")
            fig.savefig(output, bbox_inches="tight", pad_inches=0.075, transparent=True)
            plt.close(fig)
            image = Image.open(output)
            manifest.append({
                "slide": slide_number,
                "index": equation_index,
                "path": str(output),
                "width_px": image.width,
                "height_px": image.height,
                "aspect_ratio": round(image.width / image.height, 4),
                "latex": latex,
                "source_text": equations[slide_number][equation_index - 1],
            })
    (assets / "equations.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Rendered {len(manifest)} equations on {len(EQUATIONS)} slides")


if __name__ == "__main__":
    main()
