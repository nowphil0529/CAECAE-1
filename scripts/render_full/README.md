# render_full: full 360 deg housing image (D01)

Image only, no mesh and no solve. SpaceClaim builds the full D01 housing (H 10 mm, t 0.3 mm, N 43; same dimensions as
scripts/D_design/sc_d_sector.py), Mechanical exports an isometric view.

- Run: `RunWB2.exe -I -X -R C:\cfdwork\render_full\wb_full.wbjn` (copy both files to C:\cfdwork\render_full first; paths are fixed there)
- Output: `housing_D01_full_iso.png` (2000 x 1400), copied to `report/figs_v1/fig_D01_housing_full_iso.png`
- Check: SpaceClaim volume 4.0407e-5 m3 x 2700 kg/m3 = 109.1 g, same as the D01 housing mass
- Stop the worker first (`stop_worker.ps1`): the student licence allows one ANSYS session
