import ROOT
import CMGRDF
from CMGRDF.collectionUtils import DefineMinMass, DefineSkimmedCollection, DefineP4, Define


plots = [

    #Total yields or flavor/charge distributions:
    CMGRDF.Plot("TotWeight",
                "0",
                (1,-0.5,0.5),
                xTitle="Number of events"),

    #Some kinematic observables:
    CMGRDF.Plot("lep1_pt",
                "LepFO_pt[0]",
                (20, 10,200),
                xTitle="p_{Tcone}(leading lep.)",
                ),

    CMGRDF.Plot("lep1_eta",
                "LepFO_eta[0]",
                (20,-2.5,2.5),
                xTitle="#eta(leading lep.)",
                moreY=1.7),

    CMGRDF.Plot("lep1_phi",
                "LepFO_phi[0]",
                (20,-3.15,3.15),
                xTitle="#phi(leading lep.)",
                moreY=1.7),

    CMGRDF.Plot("lep2_pt",
                "LepFO_pt[1]",
                (20, 10, 160),
                xTitle="p_{Tcone}(lep 2)"),

    CMGRDF.Plot("lep2_eta",
                "LepFO_eta[1]",
                (20,-2.5,2.5),
                xTitle="#eta(lep 2)",
                moreY=1.7),

    CMGRDF.Plot("lep2_phi",
                "LepFO_phi[1]",
                (20,-3.15,3.15),
                xTitle="#phi (lep 2)"),

    CMGRDF.Plot("met",
                "MET_pt",
                (20, 30,160)),

    #Some Jet observables:
    CMGRDF.Plot("nJet30",
                "nJet30",
                (9,-0.5,8.5),
                xTitle="N(jet, p_{t}>30)"),

    CMGRDF.Plot("nBJet25_tight",
                "nBJetTight25",
                (9,-0.5,8.5),
                xTitle="N(b-tag tight, p_{t}>25)"),

    CMGRDF.Plot("nBJet25_loose",
                "nBJetLoose25",
                (9,-0.5,8.5),
                xTitle="N(b-tag loose, p_{t}>25)"),

    CMGRDF.Plot("nBJet25_medium",
                "nBJetMedium25",
                (9,-0.5,8.5),
                xTitle="N(b-tag medium, p_{t}>25)"),

    CMGRDF.Plot("nJet25",
                "nJet25",
                (9,-0.5,8.5),
                xTitle="N(jet, p_{t}>25)"),

    CMGRDF.Plot("jet1_pt",
                "SelJet_pt[0]",
                (20, 0, 400),
                xTitle="p_{T}(leading jet)"),

    CMGRDF.Plot("jet1_eta",
                "SelJet_eta[0]",
                (20, -5.0, 5.0),
                xTitle="#eta(leading jet)"),

    CMGRDF.Plot("jet1_phi",
                "SelJet_phi[0]",
                (20, -3.14, 3.14),
                xTitle="#phi(leading jet)"),

    CMGRDF.Plot("jet2_pt",
                "SelJet_pt[1]",
                (20, 0, 400),
                xTitle="p_{T}(jet 2)"),

    CMGRDF.Plot("jet2_eta",
                "SelJet_eta[1]",
                (20, -3.14, 3.14),
                xTitle="#eta(jet 2)"),

    CMGRDF.Plot("jet2_phi",
                "SelJet_phi[1]",
                (20, -5.0, 5.0),
                xTitle="#phi(jet 2)"),

    CMGRDF.Plot("jet3_pt",
                "SelJet_pt[3]",
                (20, 0, 400),
                xTitle="p_{T}(jet 3)"),

    CMGRDF.Plot("jet3_eta",
                "SelJet_eta[3]",
                (20, -3.14, 3.14),
                xTitle="#eta(jet 3)"),

    CMGRDF.Plot("jet3_phi",
                "SelJet_phi[3]",
                (20, -5.0, 5.0),
                xTitle="#phi(jet 3)"),

    CMGRDF.Plot("Nvert",
                "PV_npvsGood",
                (20,0,100),
                xTitle="NVertex"),
                
    #CMGRDF.Plot("dump",
    #            "dumpEvet",
    #            (20,0,200),
    #            xTitle="blah"),
    ]

plots_2l = [
    CMGRDF.Plot("charge",
                "(LepFO_charge[0] + LepFO_charge[1])",
                (2,-1.5,1.5),
                xTitle="charge",
                legend="TL",
                moreY=1.5),

    CMGRDF.Plot("mll",
                "(LepFO_p4[0]+LepFO_p4[1]).M()",
                (10,0,400),
                xTitle="M_{3l}",
                includeOverflows=False),

    CMGRDF.Plot("lep_pdgId",
                "(abs(LepFO_pdgId[0])==13) + (abs(LepFO_pdgId[1])==13)",
                (4, -0.5, 3.5),
                legend="TL",
                xTitle="Number of muons"),
    ]

plots_3l = [
    CMGRDF.Plot("charge",
                "(LepFO1_charge + LepFO2_charge + LepFO3_charge)",
                (2,-1.5,1.5),
                xTitle="charge",
                legend="TL",
                moreY=1.5),

    CMGRDF.Plot("m3l",
                "(LepFO_p4[0]+LepFO_p4[1]+LepFO_p4[2]).M()",
                (10,0,400),
                xTitle="M_{3l}",
                includeOverflows=False),

    CMGRDF.Plot("lep_pdgId",
                "(abs(LepFO_pdgId[0])==13) + (abs(LepFO_pdgId[1])==13) + (abs(LepFO_pdgId[2])==13)",
                (4, -0.5, 3.5),
                legend="TL",
                xTitle="Number of muons"),
    ]

