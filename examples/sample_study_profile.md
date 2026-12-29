# Mechanics of Materials — Final Exam Sprint Profile (Example)

> This is a sanitized example showing how `study_profile.md` tracks real mastery, mistakes, deferred hard topics, and exam templates across multiple conversations.

## 1. Course & Exam Overview
- Course & Textbook: Mechanics of Materials I (7th Ed.)
- Days Remaining: 5 days (single-course sprint)
- Format & Scope: Closed-book; Chapters 1-11 + Appendix I (Chapter 13 excluded)
- Target Score: 85-90+
- Deliverable Folder: `./Mechanics_of_Materials/`
- Build Workspace: `./sprint_workspace/mechanics_of_materials/`

## 2. Deliverable Checklist
- [x] Full Sprint Study Guide (36 pages, `.pdf` + `.tex`)
- [x] Workbook Full Solution Manual (92 pages, `.pdf` + `.tex`)
- [x] Online Tests Full Solution Guide (10 tests / 95 Qs / 64 figures, `.pdf` + `.tex`)
- [x] Visual Topic Cheatsheet: Chapter 8 Combined Loading (8 pages, `.pdf` + `.tex`)
- [x] Personal Final Sprint Notes & 6 Big-Problem Templates (7 pages, `.pdf` + `.tex`)
- [ ] Closed-Book Mock Exam & Rubric Grading (optional)

## 3. Chapter Mastery Tracker
| Chapter | Exam Weight | Status | Key Focus Qs | Notes |
| :--- | :--- | :--- | :--- | :--- |
| Ch. 1-2 Axial Tension/Compression | 12-15 pts | Mastered | Statically indeterminate bar | Watch unit bucket (`N-mm` vs `kN-m`) |
| Ch. 3 Torsion | 10-12 pts | Mastered | Hollow shaft strength & stiffness | Remember `T = 9550 * P / n` |
| Ch. 4-5 Bending Internal Force & Stress | 15 pts | Mastered | Shear/moment diagram + normal/shear stress | Area method works smoothly |
| Ch. 7 Stress State & Failure Theories | 10-12 pts | Mastered | Inclined plane + principal stress + 3rd/4th theory | Never drop hidden `0` in 2D sorting |
| Ch. 8 Combined Loading | 12-15 pts | Deferred -> Returned | Belt-pulley bending + torsion shaft | Unlocked via Visual Topic Cheatsheet |
| Ch. 9 Buckling of Columns | 12-13 pts | Mastered | Euler vs empirical check + `n >= n_st` | Check both instability planes for rectangular sections |

## 4. Verified Personal Mistake Patterns
- **[Units & Powers of 10]**: Forgetting `x10^6` when converting `kN*m` into `N*mm`, or leaving final deflection in `m` instead of `mm`.
- **[Signs & Directions]**: Right-face counterclockwise shear stress is **negative** (`tau_xy < 0`); equilibrium moment terms accidentally written with the same sign.
- **[Formula & Reading Traps]**: Confusing bending section modulus `W_z = pi*d^3/32` with polar modulus `W_p = pi*d^3/16`; double-check number of shear planes vs number of plates.

## 5. Red-Flag Hard Topics (Anti-Stuck Log)
- **Chapter 8 (Combined Loading)**: Triggered Anti-Stuck Off-Ramp -> generated dedicated 8-page Visual Topic Cheatsheet PDF ("Belt-Pulley Translator" + 5-step recipe), finished Chapters 9-11 first to lock in momentum, then returned to master Chapter 8.

## 6. High-Weight Calculation Problem Templates
1. **Statically Indeterminate Axial Bar (12 pts)**: Equilibrium + deformation compatibility + Hooke's law -> solve internal forces & stresses.
2. **Circular Shaft Torsion (10 pts)**: Power-to-torque `T = 9550 P / n` -> torque diagram -> strength `tau_max <= [tau]` & stiffness `theta_max <= [theta]`.
3. **Bending Diagrams & Stress Check (15 pts)**: Support reactions -> `F_S` / `M` diagrams -> `sigma_max = |M|_max / W_z` & `tau_max`.
4. **2D Stress State & Failure Theory (12 pts)**: Read `sigma_x, sigma_y, tau_xy, alpha` -> inclined stress -> principal stresses (sort with `0`) -> 3rd/4th theory check.
5. **Bending + Torsion Shaft (12 pts)**: Decompose belt tensions -> `M` & `T` diagrams -> dangerous point -> `sigma_r3 = sqrt(M^2 + T^2) / W_z <= [sigma]`.
6. **Column Buckling Stability (13 pts)**: Equilibrium for axial compression -> slenderness `lambda = mu*l / i` -> compare with `lambda_p, lambda_s` -> `F_cr` -> `n = F_cr / F >= n_st`.
