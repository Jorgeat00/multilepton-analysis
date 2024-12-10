""" Interesting plots for the WZ analysis """
from CMGRDF.plots import Plot

plots_wz = [
    
    # Event counts
    Plot(
        "tot_weight", 
        "1", 
        (1, 0.5, 1.5), 
        xTitle="One"
    ),
    
    # Analysis channels
    Plot(
        "flavor3l", 
        "( abs( LepFO_pdgId[ lepZ.first ]) + abs(LepFO_pdgId[ lepZ.second ]) + abs(LepFO_pdgId[ lepW ])-33 )/2", 
        (4, -0.5, 3.5), 
        xTitle="flavor", 
        legend="TL", 
        xBinLabels = ( "eee", "ee#mu", "e#mu#mu", "#mu#mu#mu")
    ),
    

    # Lepton variables
    # ---> Leading lepton from Z
    Plot(
        "lepZ1_pt", 
        f"LepFO_conePt[ lepZ.first ]", 
        (20, 25, 200), 
        xTitle = "#it{p}_{T} (l_{Z}^{1}) (GeV)", 
        legend = "TR", 
    ),
    Plot(
        "lepZ1_eta", 
        f"LepFO_eta[ lepZ.first ]", 
        (20, -2.5, 2.5), 
        xTitle = "#eta (l_{Z}^{1}) (GeV)", 
        legend = "TL", 
    ),
    Plot(
        "lepZ1_phi", 
        f"LepFO_phi[ lepZ.first ]", 
        (20, -3.14, 3.14), 
        xTitle = "#phi (l_{Z}^{1}) (GeV)", 
        legend = "TL", 
    ),
    
    # ---> Subleading lepton from Z
    Plot(
        "lepZ2_pt", 
        f"LepFO_conePt[ lepZ.second ]", 
        (20, 25, 200), 
        xTitle = "#it{p}_{T} (l_{Z}^{2}) (GeV)", 
        legend = "TL", 
    ),
    Plot(
        "lepZ2_eta", 
        f"LepFO_eta[ lepZ.second ]", 
        (20, -2.5, 2.5), 
        xTitle = "#eta (l_{Z}^{2}) (GeV)", 
        legend = "TL", 
    ),
    Plot(
        "lepZ2_phi", 
        f"LepFO_phi[ lepZ.second ]", 
        (20, -3.14, 3.14), 
        xTitle = "#phi (l_{Z}^{2}) (GeV)", 
        legend = "TR", 
    ),
    
    
    # ---> Lepton from W
    Plot(
        "lepW_pt", 
        f"LepFO_conePt[ lepW ]", 
        (20, 25, 200), 
        xTitle = "#it{p}_{T} (l_{W}) (GeV)", 
        legend = "TR", 
    ),
    Plot(
        "lepW_eta", 
        f"LepFO_eta[ lepW ]", 
        (20, -2.5, 2.5), 
        xTitle = "#eta (l_{W}) (GeV)", 
        legend = "TL", 
    ),
    Plot(
        "lepW_phi", 
        f"LepFO_phi[ lepW ]", 
        (20, -3.14, 3.14), 
        xTitle = "#phi (l_{W}) (GeV)", 
        legend = "TL", 
    ),
    
]

