import ROOT 
import CMGRDF
from CMGRDF import Cut, AddWeight, Data, DataSample, MCSample, DataDrivenSample, Process, Define, NormUncertainty, AddWeightUncertainty, Append
from utils.dataDriven import FlipRateDefine, FakeRateDefine
from utils.systematic import systematic
from CMGRDF.cms.eras import lumiUncertainties

#P0="/data/sesanche/NanoTrees_forCMGRDF_100524_summerstudent/"
P0="root://eoscms.cern.ch//eos/cms/store/cmst3/group/tthlep/sesanche/NanoTrees_forCMGRDF_100524_summerstudent"
P = P0 + "/{era}/{name}.root"
PFs   = [ ] 
PMCs = [ ] 

data_2lss=[]
data_3l  =[]

eras=['2018', '2017', '2016', '2016APV']

class mc_process_wrapper:
    def __init__(self, name, samples, xsec="xsec", color=None, normUncertainty=None, hooks=[], eras=eras, genSumWeightName="_auto_"):
        self.name=name                            # per process
        self.samples=samples                      # per sample
        self.xsec=xsec                            # per sample
        self.color=color                          # per process
        self.normUncertainty=normUncertainty                      # per sample
        self.eras=eras                            # per process - could be changed. If changed, need to edit add_sample
        self.genSumWeightName = genSumWeightName  # per sample
        self.hooks=hooks
        
        if type(self.samples) != list:
            self.samples=[samples]
        
        if type(self.xsec) != list:
            self.xsec=[self.xsec for _ in self.samples]
        if type(self.genSumWeightName) != list:
            self.genSumWeightName=[self.genSumWeightName for _ in self.samples]

        if len(self.xsec) != len(self.samples) or len(self.genSumWeightName) != len(self.samples):
            raise RuntimeError("xsec, samples and gensumweights are not consistent in length") 

    def add_sample( self, sample, xsec="xsec", genSumWeightName="_auto_"):
        self.add_samples( [sample], [xsec], [genSumWeightName])

    def add_samples( self, sample, xsec="xsec", genSumWeightName="_auto_"):
        self.samples.extend( sample )
        self.xsec.extend(xsec)
        self.genSumWeightName.extend( genSumWeightName )

    def get_cmgrdf_samples( self, hooks, eras ): # override eras, add hooks 
        if eras is None:
            eras=self.eras

        hooks=hooks+self.hooks
        return [ MCSample(x, P, friends=PFs+PMCs, xsec=xsec_x, eras=eras,
                          hooks=hooks, genSumWeightName=genSumWeightName_x) for (x, xsec_x,genSumWeightName_x) in zip(self.samples, self.xsec, self.genSumWeightName)]

    def get_cmgrdf( self, hooks=[], eras=None ):
            
        return Process( self.name, self.get_cmgrdf_samples(hooks, eras),
                        fillColor=self.color, normUncertainty=self.normUncertainty)


rares=mc_process_wrapper( "Rares", "VHToNonbb,TTTT,TTWH,WWW,WWZ,WZG,WZZ,ZZZ,tWll_tlep_wlep,tWll_tlep_whad,tWll_thad_wlep,TTHnobb_fxfx".split(","), xsec="xsec",
                              color=ROOT.kAzure-9, eras=eras, normUncertainty=[NormUncertainty("rares_norm", 1.5)]+lumiUncertainties)
rares.add_samples( [ "TTWW",     "THQ_ctcvcp"                      , "THW_ctcvcp"                      , "TTWToLNu_fxfx", "TTWJetsToLNu_EWK_5f_NLO"],
                   [ "0.006981", "0.07096*LHEReweightingWeight[11]", "0.01561*LHEReweightingWeight[11]", "0.1960"       , "xsec"],
                   [ "_auto_",   "LHEReweightingSumw[11]/LHEScaleSumw[4]*genEventSumw", "LHEReweightingSumw[11]/LHEScaleSumw[4]*genEventSumw", "_auto_", "_auto_"])


fsr_common=AddWeightUncertainty("FSR", "PSWeight[1]", "PSWeight[3]")
prompt_processes = [
    rares,
    mc_process_wrapper( "tZq", "TZQToLL", "xsec", color=ROOT.kRed, normUncertainty=[NormUncertainty("tZq_norm", 1.1)]+ lumiUncertainties, eras=eras, hooks=[Append(x) for x in [ fsr_common, AddWeightUncertainty("tZQ_ISR", "PSWeight[0]", "PSWeight[2]")]]),
    mc_process_wrapper( "TTZ", [ "TTZToLLNuNu_amc", "TTZToLLNuNu_m1to10", "TTSemi_pow", "TTLep_pow"], ["0.281", "0.082", "xsec", "xsec"], normUncertainty=[NormUncertainty("ttZ_norm", 1.1)]+ lumiUncertainties, eras=eras, color=ROOT.kSpring+2 , hooks=[Append(x) for x in [ fsr_common, AddWeightUncertainty("ttZ_ISR", "PSWeight[0]", "PSWeight[2]")]] ),
    mc_process_wrapper( "Diboson", ["WZTo3LNu_fxfx", "ZZTo4L"], ["5.28", "xsec"], normUncertainty=[NormUncertainty("diboson_norm", 1.2)]+ lumiUncertainties, eras=eras, color=ROOT.kViolet-4, hooks=[Append(AddWeightUncertainty("diboson_njets", "1+0.1*max(nJet25,5)"))])
]



data_samples={}
data_samples['2018']=    [(f"{pd}_Run2018{era}_UL18_GT36", era)   for pd in ["DoubleMuon", "SingleMuon", "MuonEG", "EGamma"] for era in ['A', 'B', 'C', 'D']] 
data_samples['2017']=    [(f"{pd}_Run2017{era}_UL2017", era)        for pd in ["DoubleEG", "DoubleMuon", "MuonEG", "SingleElectron", "SingleMuon"] for era in ['B', 'C', 'D', 'E', 'F']]
data_samples['2016']=    [(f"{pd}_Run2016{era}_UL16", era)        for pd in ["DoubleEG", "DoubleMuon", "MuonEG", "SingleElectron", "SingleMuon"] for era in ['F', 'G', 'H']]
data_samples['2016APV']= [(f"{pd}_Run2016{era}_HIPM_UL16",era[0]) for pd in ["DoubleEG", "DoubleMuon", "MuonEG", "SingleElectron", "SingleMuon"] for era in ['Bv2', 'C', 'D', 'E', 'F']]

conversion_samples=["TTGJets", "TGJets_lep", "ZGTo2LG"] 

flipSign=CMGRDF.modifiers.Replace( Cut("opposite-sign", "LepFO_charge[0]*LepFO_charge[1] < 0"), name='same-sign')

applRegion_2lss=CMGRDF.modifiers.Replace( Cut("application_region", "!(LepFO_isTight[0] && LepFO_isTight[1])"), name="TT")
applRegion_3l  =CMGRDF.modifiers.Replace( Cut("application_region", "!(LepFO_isTight[0] && LepFO_isTight[1] && LepFO_isTight[2])"), name="TTT")
negativeWeight=CMGRDF.modifiers.Append( AddWeight("negWeight", "-1", onData=False, onDataDriven=False, onMC=True))


lepton_gen_flags = [
    Define( "LepFO_isMatchRightCharge", "((LepFO_genPartFlav==1) | (LepFO_genPartFlav == 15)) & (isMatchCharge(LepFO_pdgId,LepFO_genPartIdx,GenPart_pdgId))" ),
    Define( "LepFO_mcMatchId", "(LepFO_genPartFlav==1) | (LepFO_genPartFlav == 15)"),
    Define( "LepFO_mcPromptGamma", "LepFO_genPartFlav==22"),
]

prompt_2lss_selection = CMGRDF.modifiers.Append( lepton_gen_flags + [Cut("gen_prompt_2lss", "(LepFO_isMatchRightCharge[0]!=0) && (LepFO_isMatchRightCharge[1]!=0)")])
prompt_3l_selection   = CMGRDF.modifiers.Append( lepton_gen_flags + [Cut("gen_prompt_3l"  , "(LepFO_mcMatchId[0]!=0) && (LepFO_mcMatchId[1]!=0)  && (LepFO_mcMatchId[2]!=0)")])
conv_2lss_selection = CMGRDF.modifiers.Append( lepton_gen_flags + [Cut("gen_conv_2lss", "(LepFO_mcPromptGamma[0]==1) | (LepFO_mcPromptGamma[1]==1)")])
conv_3l_selection   = CMGRDF.modifiers.Append( lepton_gen_flags + [Cut("gen_conv_3l"  , "(LepFO_mcPromptGamma[0]==1) | (LepFO_mcPromptGamma[1]==1) | (LepFO_mcPromptGamma[2]==1)")])


for era in eras:

    flipRate=CMGRDF.modifiers.Append( FlipRateDefine( era=era ))
    fakeRate_2lss=CMGRDF.modifiers.Append( FakeRateDefine( era=era, nlep=2, doSyst=True ))
    fakeRate_3l  =CMGRDF.modifiers.Append( FakeRateDefine( era=era, nlep=3, doSyst=True ))
    fakeRateWeight_2lss=CMGRDF.modifiers.Append( AddWeight("frWeight", "fake_rate_weight_2l", onData=False, onDataDriven=True, onMC=True))
    fakeRateWeight_3l  =CMGRDF.modifiers.Append( AddWeight("frWeight", "fake_rate_weight_3l", onData=False, onDataDriven=True, onMC=True))

    for_data=[]
    for_flips=[]
    for_fakes_2lss=[]; for_fakes_3l=[]
    for sample,subera in data_samples[era]:
        for_data.append(  DataSample( sample, P, friends=PFs, eras=[era], subera=subera ))
        for_flips      .append( DataDrivenSample( sample, P, friends=PFs, eras=[era], subera=subera, weight="flip_rate_weight", hooks=[flipSign,flipRate]))
        for_fakes_2lss .append( DataDrivenSample( sample, P, friends=PFs, eras=[era], weight="1", subera=subera, hooks=[applRegion_2lss,fakeRate_2lss,fakeRateWeight_2lss], suffix="_AR" ))
        for_fakes_3l   .append( DataDrivenSample( sample, P, friends=PFs, eras=[era], weight="1", subera=subera, hooks=[applRegion_3l  ,fakeRate_3l  ,fakeRateWeight_3l, ], suffix="_AR" ) )

    
    data_2lss.append( Data( for_data )  )
    data_3l  .append( Data( for_data ) )


    data_2lss.append( Process( "Flips", for_flips , fillColor=ROOT.kBlack,fillStyle=3006))

    for proc in prompt_processes:
        data_2lss.append( proc.get_cmgrdf(hooks=[prompt_2lss_selection], eras=[era]) )
        data_3l.append( proc.get_cmgrdf(hooks=[prompt_3l_selection], eras=[era]) )
    
    
    prompt_sub_2lss=[]
    prompt_sub_3l=[]
    for proc in prompt_processes:
        prompt_sub_2lss.extend( proc.get_cmgrdf_samples( hooks=[applRegion_2lss,fakeRate_2lss,fakeRateWeight_2lss,negativeWeight, prompt_2lss_selection], eras=[era]) )
        prompt_sub_3l  .extend( proc.get_cmgrdf_samples( hooks=[applRegion_3l,fakeRate_3l,fakeRateWeight_3l,negativeWeight, prompt_3l_selection], eras=[era]))


    data_2lss.append( Process( "Fakes",
                               for_fakes_2lss + prompt_sub_2lss , fillColor=ROOT.kBlack,fillStyle=3005))  
    data_3l  .append( Process( "Fakes",
                               for_fakes_3l   + prompt_sub_3l , fillColor=ROOT.kBlack,fillStyle=3005))
    
    

    data_2lss.append( Process( "Conversions", [MCSample(sample,  P, friends=PFs+PMCs, xsec="xsec", eras=[era], hooks=[conv_2lss_selection], suffix="_conv") for sample in conversion_samples], fillColor=ROOT.kOrange, normUncertaintyertainty=[NormUncertainty("conv_norm", 1.3)]+ lumiUncertainties))
    data_3l  .append( Process( "Conversions", [MCSample(sample,  P, friends=PFs+PMCs, xsec="xsec", eras=[era], hooks=[conv_3l_selection], suffix="_conv")   for sample in conversion_samples], fillColor=ROOT.kOrange, normUncertaintyertainty=[NormUncertainty("conv_norm", 1.3)]+ lumiUncertainties))



