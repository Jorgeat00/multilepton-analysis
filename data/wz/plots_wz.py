""" Interesting plots for the WZ analysis """
from CMGRDF.plots import Plot
from copy import deepcopy

srwz_plots = {
    # Event counts
    "tot_weight" : Plot(
        "tot_weight", 
        "1", 
        (1, 0.5, 1.5), 
        xTitle="One"
    ),
    
    # Analysis channels
    "flavor3l" : Plot(
        "flavor3l", 
        "( abs( LepFO_pdgId[ lepZ.first ]) + abs(LepFO_pdgId[ lepZ.second ]) + abs(LepFO_pdgId[ lepW ])-33 )/2", 
        (4, -0.5, 3.5), 
        xTitle="flavor", 
        legend="TL", 
        xBinLabels = ( "eee", "ee#mu", "e#mu#mu", "#mu#mu#mu")
    ),
    
    # Lepton variables
    # ---> Leading lepton from Z
    "lepZ1_pt" : Plot(
        "lepZ1_pt", 
        f"LepFO_conePt[ lepZ.first ]", 
        (10, 20, 200), 
        xTitle = "#it{p}_{T} (l_{Z}^{1}) (GeV)", 
        legend = "TR", 
    ),
    "lepZ1_eta" : Plot(
        "lepZ1_eta", 
        f"LepFO_eta[ lepZ.first ]", 
        (20, -2.5, 2.5), 
        xTitle = "#eta (l_{Z}^{1}) (GeV)", 
        legend = "TL", 
    ),
    "lepZ1_phi" : Plot(
        "lepZ1_phi", 
        f"LepFO_phi[ lepZ.first ]", 
        (20, -3.14, 3.14), 
        xTitle = "#phi (l_{Z}^{1}) (GeV)", 
        legend = "TL", 
    ),
    
    # ---> Subleading lepton from Z
    "lepZ2_pt" : Plot(
        "lepZ2_pt", 
        f"LepFO_conePt[ lepZ.second ]", 
        (10, 20, 140), 
        xTitle = "#it{p}_{T} (l_{Z}^{2}) (GeV)", 
        legend = "TL", 
    ),
    "lepZ2_eta" : Plot(
        "lepZ2_eta", 
        f"LepFO_eta[ lepZ.second ]", 
        (20, -2.5, 2.5), 
        xTitle = "#eta (l_{Z}^{2}) (GeV)", 
        legend = "TL", 
    ),
    "lepZ2_phi" : Plot(
        "lepZ2_phi", 
        f"LepFO_phi[ lepZ.second ]", 
        (20, -3.14, 3.14), 
        xTitle = "#phi (l_{Z}^{2}) (GeV)", 
        legend = "TR", 
    ),
    
    
    # ---> Lepton from W
    "lepW_pt" : Plot(
        "lepW_pt", 
        f"LepFO_conePt[ lepW ]", 
        (10, 0, 160), 
        xTitle = "#it{p}_{T} (l_{W}) (GeV)", 
        legend = "TR", 
    ),
    "lepW_eta" : Plot(
        "lepW_eta", 
        f"LepFO_eta[ lepW ]", 
        (20, -2.5, 2.5), 
        xTitle = "#eta (l_{W}) (GeV)", 
        legend = "TL", 
    ),
    "lepW_phi" : Plot(
        "lepW_phi", 
        f"LepFO_phi[ lepW ]", 
        (20, -3.14, 3.14), 
        xTitle = "#phi (l_{W}) (GeV)", 
        legend = "TL", 
    ),
    
}

crzz_plots = deepcopy( srwz_plots )
crttz_plots = deepcopy( srwz_plots )
crxgamma_plots = deepcopy( srwz_plots )