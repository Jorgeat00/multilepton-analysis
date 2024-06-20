import os
import ROOT

from CMGRDF.flow import Define
from CMGRDF.CorrectionlibFactory import CorrectionlibFactory
from CMGRDF.cms.eras import run2eras
from CMSJMECalculators import loadJMESystematicsCalculators
from CMSJMECalculators.jetdatabasecache import JetDatabaseCache

jecTags={
    '2016'   : 'Summer19UL16_V7_MC',
    '2016APV': 'Summer19UL16_V7_MC',
    '2017'   : 'Summer19UL17_V5_MC',
    '2018'   : 'Summer19UL18_V5_MC',
    '2022'   : 'Summer22_22Sep2023_V2_MC',
    '2022EE' : 'Summer22EE_22Sep2023_V2_MC', 
}

jecTagsDATA={
    "2022C" : "Summer22_22Sep2023_RunCD_V2_DATA",
    "2022D" : "Summer22_22Sep2023_RunCD_V2_DATA",
    "2022EEE" : "Summer22EE_22Sep2023_RunE_V2_DATA",
    "2022EEF" : "Summer22EE_22Sep2023_RunF_V2_DATA",
    "2022EEG" : "Summer22EE_22Sep2023_RunG_V2_DATA",
}
    

jerTags={
    '2016APV': 'Summer20UL16APV_JRV3_MC',
    '2016'   : 'Summer20UL16_JRV3_MC',
    '2017'   : 'Summer19UL17_JRV2_MC',
    '2018'   : 'Summer19UL18_JRV2_MC',
    '2022'   : 'Summer22_22Sep2023_JRV1_MC', # check if these are the recommended ones
    '2022EE'   : 'Summer22EE_22Sep2023_JRV1_MC'
}

class JMEUncertaintiesDefine( Define ):
    def __init__(self, era, subera="", splitJER=False, uncSources=["Total"], isData=False, doMET=True, jetAlgo="AK4PFchs", suffix="", **options ):
        if doMET:
            super().__init__("PuppiMET_T1",
                             f'''cmgJetVarCalc{suffix}.produce(Jet_pt, Jet_eta, Jet_phi, Jet_mass,
                             Jet_rawFactor, Jet_area,
                             Jet_muonSubtrFactor,Jet_neEmEF,Jet_chEmEF, Jet_jetId,
                             Rho_fixedGridRhoFastjetAll,
                             Jet_partonFlavour, 42,
                             GenJet_pt, GenJet_eta, GenJet_phi,GenJet_mass,
                             RawPuppiMET_phi, RawPuppiMET_pt, 
                             PuppiMET_ptUnclusteredUp*TMath::Cos(PuppiMET_phiUnclusteredUp), PuppiMET_ptUnclusteredUp*TMath::Sin(PuppiMET_phiUnclusteredUp), 
                             CorrT1METJet_rawPt, CorrT1METJet_eta, CorrT1METJet_phi, CorrT1METJet_area,
                             CorrT1METJet_muonSubtrFactor, CorrT1METJet_neEmEF, CorrT1METJet_chEmEF
                             )''',
                             onData=isData, onDataDriven=isData, **options)
        else:
            super().__init__("ak4JetVars",
                             f'''cmgJetVarCalc{suffix}.produce(Jet_pt, Jet_eta, Jet_phi, Jet_mass,
                             Jet_rawFactor, Jet_area,
                             Jet_jetId, Rho_fixedGridRhoFastjetAll,
                             Jet_partonFlavour, 42,
                             GenJet_pt, GenJet_eta, GenJet_phi,GenJet_mass)''',
                             onData=isData, onDataDriven=isData, **options)
        self.era=era
        self._init = False
        self.splitJER=splitJER
        self.uncSources=uncSources
        self.isData=isData
        self.subera=subera
        self.doMET=doMET
        self.jetAlgo=jetAlgo
        self.suffix=suffix

        
    def init(self ):
        loadJMESystematicsCalculators()
        if self.doMET:
            ROOT.gROOT.ProcessLine("Type1METVariationsCalculator cmgJetVarCalc%s{};"%self.suffix)
        else:
            ROOT.gROOT.ProcessLine("JetVariationsCalculator cmgJetVarCalc%s{};"%self.suffix)

        calc = getattr(ROOT, "cmgJetVarCalc%s"%self.suffix)
        jecParams = getattr(ROOT, "std::vector<JetCorrectorParameters>")()

        if self.isData:
            jecFile              = "data/jme/" + jecTagsDATA[self.era+self.subera]+ "_L1FastJet_"+ self.jetAlgo + ".txt"
        else:
            jecFile              = "data/jme/" + jecTags[self.era]+ "_L1FastJet_" + self.jetAlgo + ".txt"

        jecParams.push_back(ROOT.JetCorrectorParameters(jecFile))
        calc.setJEC(jecParams)
        if self.doMET:
            calc.setL1JEC(jecParams)

        if not self.isData: # no uncertainties or jet smearing for data
            jecFile_Unc          = "data/jme/" +  jecTags[self.era] +  "_Uncertainty_"  + self.jetAlgo + ".txt"  # no need for suberas in the mc 
            jerFile_ptresolution = "data/jme/" +  jerTags[self.era] +  "_PtResolution_" + self.jetAlgo + ".txt"
            jerFile_SM           = "data/jme/" +  jerTags[self.era] +  "_SF_"           + self.jetAlgo + ".txt"

            # calculate JES uncertainties (repeat for all sources)
            jcp_unc = ROOT.JetCorrectorParameters(jecFile_Unc)

            for unc in self.uncSources:
                calc.addJESUncertainty(unc, jcp_unc)
            # Smear jets, with JER uncertainty
            calc.setSmearing(jerFile_ptresolution, jerFile_SM,
                             self.splitJER,       # decorrelate for different regions
                             True, 0.2, 3.)  # use hybrid recipe, matching parameters

        
        self._init=True

    def _attach( self, rdf) :
        if not self._init:
            self.init()

        try:
            rdf=rdf.Define(self.name, self.expr)
            return rdf
        except BaseException:
            print(f"ERROR attaching Define({self.name}, {self.expr}")
            raise

