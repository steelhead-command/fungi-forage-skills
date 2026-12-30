#!/bin/zsh
# smoke: the golden case. Rebuilds the M1 chanterelle with the funnel generator into Art/finds3d/_smoke and checks that
# the export matches App/Resources/Finds3D/m1_chanterelle.usdz vertex for vertex (read only), plus a parameterised
# funnel (longer stem) to prove the profile parameters work. ~10-20 s.
HERE=${0:A:h}
APP=${HERE:h:h:h:h}
OUT=$APP/Art/finds3d/_smoke
zsh $HERE/run_heavy.zsh smoke-golden build.py -- --golden --out $OUT/golden || exit $?
zsh $HERE/run_heavy.zsh smoke-check check.py -- --dir $OUT/golden --golden $APP/App/Resources/Finds3D/m1_chanterelle.usdz || exit $?
cat > $OUT/plan_param.json <<J
{"species": "smoke_funnel", "shape": "funnel", "seed": 119, "cm_per_unit": null,
 "params": {"stem_len_over_cap": 0.75, "stem_w_over_cap": 0.2, "fork": true},
 "colours": {"top": "#F2A93B", "top_dark": "#DE8E2A", "under": "#F0B866", "under_dark": "#D99A4A", "stem": "#F0B866", "foot": "#F0B866"},
 "colour_source": "smoke test placeholder [p]", "texture": {"source": "procedural"}, "out_dir": "$OUT/param"}
J
zsh $HERE/run_heavy.zsh smoke-param build.py -- --plan $OUT/plan_param.json || exit $?
zsh $HERE/run_heavy.zsh smoke-param-check check.py -- --dir $OUT/param
