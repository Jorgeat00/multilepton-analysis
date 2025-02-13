import ROOT
import CMGRDF
from CMGRDF import Cut, AddWeight, Data, DataSample, MCSample, DataDrivenSample, Process, Define, NormUncertainty, AddWeightUncertainty, Append, MCGroup
from CMGRDF.cms.eras import lumiUncertainties

from utils.dataDriven import FlipRateDefine, FakeRateDefine
from CMGRDF.modifiers import Append
from CMGRDF.flow import Define, ReDefine, Vary
from data.common_hooks import *

P="root://eoscms.cern.ch//eos/cms/store/cmst3/group/tthlep/sesanche/NanoTrees_forCMGRDF_100524_summerstudent/{era}/{name}.root"

rares="THQ_ctcvcp_sm,THW_ctcvcp_sm,TTHtoNon2B,TTLNu_1Jets,WZZ,ZZZ,TWZ_Tto2Q_WtoLNu_Zto2L_DR1,TWZ_TtoLNu_Wto2Q_Zto2L_DR1,TWZ_TtoLNu_WtoLNu_Zto2L_DR1".split(",")
ttzs=[ "TTLL_MLL_50","TTLL_MLL_4to50", "TTto2L2Nu" ]
dibosons=["WZto3LNu","ZZto4L"]
prompt_processes=  rares + ["TZQB"]+ttzs+dibosons

conversion_samples = ["TTG_1Jets_PTG_100to200", "TTG_1Jets_PTG_10to100", "TTG_1Jets_PTG_200","WGtoLNuG_PTG_100to200", "WGtoLNuG_PTG_10to100", "WZGtoLNuZG", "DYto2L_2Jets_MLL_50"]

eras=['2022', '2022EE']

data_3l = [
    Process( "Rares", MCGroup("Rares", makeMCs(rares,[prompt_3l_selection], eras,P)), fillColor=ROOT.kAzure-9, normUncertainty=[NormUncertainty("CMS_TOP24012_raresnorm", 1.5)]+lumiUncertainties),
    Process( "tZq"  , makeMCs("TZQB", [prompt_3l_selection]+[Append(x) for x in [ fsr_common, AddWeightUncertainty("tZq_ps_isr", "PSWeight[0]", "PSWeight[2]")]], eras,P), fillColor=ROOT.kRed, normUncertainty=[NormUncertainty("tZq_norm", 1.1)]+lumiUncertainties),
    Process( "TTZ"  , MCGroup("TTZ", makeMCs( ttzs, [Append(AddWeight('kfactor', str(1.12))), prompt_3l_selection]+[Append(x) for x in [ fsr_common, AddWeightUncertainty("ttZ_ps_isr", "PSWeight[0]", "PSWeight[2]") ]],eras,P)), fillColor=ROOT.kSpring+2, normUncertainty=[NormUncertainty("ttZ_norm", 1.1)]+ lumiUncertainties),
    Process( "Diboson"   , MCGroup( "Diboson", makeMCs( dibosons, [prompt_3l_selection,Append(AddWeightUncertainty("diboson_njets", "1+0.1*min(nJet25,5)"))], eras,P)), fillColor=ROOT.kViolet-4,normUncertainty=[NormUncertainty("CMS_TOP24012_dibosonnorm", 1.2)]+ lumiUncertainties),
    Process( "Conversions", MCGroup("Conversions", makeMCs( conversion_samples, [conv_3l_selection], eras,P)), fillColor=ROOT.kOrange, normUncertaintyertainty=[NormUncertainty("CMS_TOP24012_convnorm", 1.3)]+ lumiUncertainties),
]

                                                                                                                                                                               
data_samples = {
    '2022'   : [("C", "EGamma_Run2022C"), ("D", "EGamma_Run2022D"),("C", "MuonEG_Run2022C"),("D", "MuonEG_Run2022D"), ("C", "Muon_Run2022C"),("D", "Muon_Run2022D"), ("C", "DoubleMuon_Run2022C"), ("C","SingleMuon_Run2022C")],
    '2022EE' : [("G","EGamma_Run2022G"),("G", "MuonEG_Run2022G"),("G", "Muon_Run2022G"), ( "E", "EGamma_Run2022E"), ("F", "EGamma_Run2022F"),("E", "MuonEG_Run2022E"),("F", "MuonEG_Run2022F"),("E","Muon_Run2022E"),("F", "Muon_Run2022F")],
}

for_data=[]
for_fakes_3l=[]

for era in [ '2022', '2022EE']:
    fakeRate_3l  =CMGRDF.modifiers.Append( FakeRateDefine( era=era, nlep=3, doSyst=True ))
    fakeRateWeight_3l  =CMGRDF.modifiers.Append( AddWeight("frWeight", "fake_rate_weight_3l", onData=False, onDataDriven=True, onMC=True))
    for_fakes_3l.extend( makeMCs(prompt_processes, [applRegion_3l,fakeRate_3l,fakeRateWeight_3l,negativeWeight, prompt_3l_selection], [era],P))

    for subera, sample in data_samples[era]:
        for_data.append( DataSample( sample, P, eras=[era], subera=subera))
        for_fakes_3l.append( DataDrivenSample( sample, P, eras=[era], weight="1", subera=subera, hooks=[applRegion_3l  ,fakeRate_3l  ,fakeRateWeight_3l, ], suffix="_AR" ) )
    

data_3l.append( Data( for_data ) )

data_3l  .append( Process( "Fakes",
                           for_fakes_3l, fillColor=ROOT.kBlack,fillStyle=3005))
