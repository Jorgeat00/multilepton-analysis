""" Interesting plots for the ttH analysis """
from CMGRDF.plots import Plot

tth_plots = [
    
    # Event counts
 Plot(
        "tot_weight", # Name for output file
        "1", # Variable to plot 
        (1, 0.5, 1.5), # (nbins, x_min, x_max)
        xTitle="One" # title
    ),
    # Implementar un plot de lep1_pt lep2_pt y lep3_pt
]

