Transcribe numbers from three figure pages of Dorie, Hill, Shalit, Scott & Cervone (2019), "Automated versus do-it-yourself methods for causal inference" (ACIC 2016 competition). The page images are:
- p-20.png: Fig 2, bias (circles, left y-axis) and RMSE (triangles, right y-axis) of every black box and newly created method across the 7,700 black box datasets.
- p-21.png: Fig 3, 95% interval coverage (circles, left y-axis) and average interval length (triangles, right y-axis) of the same methods.
- p-35.png: Fig 5, PEHE of the methods that supplied individual-level estimates.
Read each method's label on the x-axis and estimate each plotted value from its position against the axis ticks. Values are approximate reads from a plot: give your best estimate to 2 decimals (3 if the axis range is below 0.1). If a point is drawn at the plot edge in gray (beyond the plotting region), write the edge value and note "beyond plot". If a label or point is unreadable, write NA and say why.
Output ONLY a CSV with header: figure,method,metric,value,note
where figure is fig2/fig3/fig5, metric is one of bias, rmse, coverage, interval_length, pehe, and note is empty or a short remark. One row per method per metric. Do not add commentary before or after the CSV.
