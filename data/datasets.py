import ROOT 
import CMGRDF
from CMGRDF import Cut, AddWeight, Data, DataSample, MCSample, DataDrivenSample, Process, Define, NormUncertainty, AddWeightUncertainty, Append, MCGroup
from utils.dataDriven import FlipRateDefine, FakeRateDefine
from CMGRDF.cms.eras import lumiUncertainties
from data.common_hooks import *


P = "root://eoscms.cern.ch//eos/cms/store/cmst3/group/tthlep/sesanche/NanoTrees_forCMGRDF_100524_summerstudent/{era}/{name}.root"


def makeMCs(names, hooks, eras):
    ret = []
    if isinstance(names, str):
        names = [names]
    for name in names:
        if isinstance(name, tuple):  # name & eras
            ret += makeMCs([name[0]], hooks, eras=[*name[1:]])
        elif isinstance(name, list):
            ret += makeMCs(name, hooks, eras=eras)
        else:
            ret.append(MCSample(name, P, xsec="xsec", eras=eras, hooks=hooks))
    return ret



eras=['2018', '2017', '2016', '2016APV']

rares="VHToNonbb,TTTT,TTWH,WWW,WWZ,WZG,WZZ,ZZZ,tWll_tlep_wlep,tWll_tlep_whad,tWll_thad_wlep,TTHnobb_fxfx,TTWToLNu_fxfx,TTWJetsToLNu_EWK_5f_NLO".split(",")
ttzs=[ "TTZToLLNuNu_amc", "TTZToLLNuNu_m1to10", "TTSemi_pow", "TTLep_pow"]
dibosons=["WZTo3LNu_fxfx", "ZZTo4L"]
prompt_processes=  rares + ["TZQToLL"]+ttzs+dibosons
conversion_samples=["TTGJets", "TGJets_lep", "ZGTo2LG"] 


data_3l = [
    Process( "Rares", MCGroup("Rares", makeMCs(rares,[prompt_3l_selection], eras)), fillColor=ROOT.kAzure-9, normUncertainty=[NormUncertainty("rares_norm", 1.5)]+lumiUncertainties),
    Process( "tZq"  , makeMCs("TZQToLL", [prompt_3l_selection]+[Append(x) for x in [ fsr_common, AddWeightUncertainty("tZQ_ISR", "PSWeight[0]", "PSWeight[2]")]], eras), fillColor=ROOT.kRed, normUncertainty=[NormUncertainty("tZq_norm", 1.1)]+lumiUncertainties),
    Process( "TTZ"  , MCGroup("TTZ", makeMCs( ttzs, [prompt_3l_selection]+[Append(x) for x in [ fsr_common, AddWeightUncertainty("ttZ_ISR", "PSWeight[0]", "PSWeight[2]") ]],eras)), fillColor=ROOT.kSpring+2, normUncertainty=[NormUncertainty("ttZ_norm", 1.1)]+ lumiUncertainties),
    Process( "Diboson"   , MCGroup("Diboson", makeMCs( dibosons, [prompt_3l_selection,Append(AddWeightUncertainty("diboson_njets", "1+0.1*max(nJet25,5)"))], eras)), fillColor=ROOT.kViolet-4,normUncertainty=[NormUncertainty("diboson_norm", 1.2)]+ lumiUncertainties),
    Process( "Conversions", MCGroup("Conversions", makeMCs( conversion_samples, [conv_3l_selection], eras)), fillColor=ROOT.kOrange, normUncertaintyertainty=[NormUncertainty("conv_norm", 1.3)]+ lumiUncertainties),
]



data_samples={}
data_samples['2018']=    [(f"{pd}_Run2018{era}_UL18_GT36", era)   for pd in ["DoubleMuon", "SingleMuon", "MuonEG", "EGamma"] for era in ['A', 'B', 'C', 'D']] 
data_samples['2017']=    [(f"{pd}_Run2017{era}_UL2017", era)        for pd in ["DoubleEG", "DoubleMuon", "MuonEG", "SingleElectron", "SingleMuon"] for era in ['B', 'C', 'D', 'E', 'F']]
data_samples['2016']=    [(f"{pd}_Run2016{era}_UL16", era)        for pd in ["DoubleEG", "DoubleMuon", "MuonEG", "SingleElectron", "SingleMuon"] for era in ['F', 'G', 'H']]
data_samples['2016APV']= [(f"{pd}_Run2016{era}_HIPM_UL16",era[0]) for pd in ["DoubleEG", "DoubleMuon", "MuonEG", "SingleElectron", "SingleMuon"] for era in ['Bv2', 'C', 'D', 'E', 'F']]


for_data=[]
for_fakes_3l=[]


for era in eras:
    fakeRate_3l  =CMGRDF.modifiers.Append( FakeRateDefine( era=era, nlep=3, doSyst=True ))
    fakeRateWeight_3l  =CMGRDF.modifiers.Append( AddWeight("frWeight", "fake_rate_weight_3l", onData=False, onDataDriven=True, onMC=True))
    for_fakes_3l.append( MCGroup( "PromptSub", makeMCs(prompt_processes, [applRegion_3l,fakeRate_3l,fakeRateWeight_3l,negativeWeight, prompt_3l_selection], [era])))

    for sample,subera in data_samples[era]:
        for_data.append(  DataSample( sample, P, eras=[era], subera=subera ))
        for_fakes_3l   .append( DataDrivenSample( sample, P, eras=[era], weight="1", subera=subera, hooks=[applRegion_3l  ,fakeRate_3l  ,fakeRateWeight_3l, ], suffix="_AR" ) )

    
data_3l  .append( Data( for_data ) )

data_3l  .append( Process( "Fakes",
                           for_fakes_3l, fillColor=ROOT.kBlack,fillStyle=3005))
    
    





