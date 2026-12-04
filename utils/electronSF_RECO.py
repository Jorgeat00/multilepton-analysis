import os
import ROOT

from CMGRDF.flow import Define, Vary
from CMGRDF.CorrectionlibFactory import CorrectionlibFactory
from CMGRDF import AddWeightUncertainty

class ElectronRecoSFDefine( Define ):
    def __init__(self, nlep, doSyst, **options):

        if len(options['eras']) != 1:
            raise RuntimeError("Can only use ElectronRecoSFDefine for a single era")
        self.era=options['eras'][0]

        self.correctorNames = {
            "2022" : '"2022Re-recoBCD"',
            "2022EE" : '"2022Re-recoE+PromptFG"',
            "2023" : '"2023PromptC"',
            "2023BPix" : '"2023PromptD"',
        }

        super().__init__( 
            f"electronSFreco_weight_{nlep}l",
            #f"electronSF_reco_{self.era}( LepTight_pt, LepTight_eta, LepTight_pdgId, {nlep}, <syst>)",
            #f"electronSF_reco_{self.era}( GoodLeptons_pt, GoodLeptons_eta, GoodLeptons_pdgId, {nlep}, <syst>)",
            f"electronSF_reco_{self.era}( ElectronGood_pt, ElectronGood_eta, ElectronGood_pdgId, {nlep}, <syst>)",
            onData=False, 
            onDataDriven=False, 
            **options
        )

        self._fname = f"data/electronSF_{self.era}.json.gz"
        self._corrname = f"Electron-ID-SF" 
        self.doSyst=doSyst
        self._init = False

    def init( self ):
        electronCorrector = CorrectionlibFactory.loadCorrector( self._fname, self._corrname, check=True )[0]
        
        if not hasattr(ROOT, f'electronSF_reco_{self.era}'): # we may load this several time, one for each nlep
            ROOT.gInterpreter.Declare('''float electronSF_reco_<era>(const ROOT::RVec<float>& pts, const ROOT::RVec<float>& etas, const ROOT::RVec<int>& pdgIds, int nlep, std::string syst  ){
        float sf=1.;

        for (int i=0; i<min(int(nlep),int(pdgIds.size())); ++i){
            if (TMath::Abs(pdgIds[i]) == 13) continue;
            
            std::string patch_string = "";

            if ( pts[i] < 20 && pts[i] >= 10) { patch_string = "RecoBelow20"; }
            if ( pts[i] >= 20 && pts[i] < 75) { patch_string = "Reco20to75"; }
            if ( pts[i] >= 75) { patch_string = "RecoAbove75"; }
            sf*=<CORRID>->evaluate({<CORRECTORNAME>, syst, patch_string, etas[i], pts[i] });
            
        }

        return sf;
}'''.replace( "<era>", self.era).replace( "<CORRID>", electronCorrector).replace("<CORRECTORNAME>", self.correctorNames[ self.era ]))

            ROOT.gInterpreter.Declare('''ROOT::RVec<float> electronSF_reco_<era>_syst( const ROOT::RVec<float>& pts, const ROOT::RVec<float>& etas, const ROOT::RVec<int>& pdgIds, int nlep, std::string syst  ){
        ROOT::RVec<float> ret={1.,1.};
        ret[0]=electronSF_reco_<era>(pts,etas,pdgIds,nlep,"sfup");
        ret[1]=electronSF_reco_<era>(pts,etas,pdgIds,nlep,"sfdown");
        return ret;
}
'''.replace( "<era>", self.era)) 
        self._init=True

    def _attach( self, rdf, withUncertainties):
        if not self._init:
            self.init()
        try:
            src = rdf
            rdf=rdf.Define(self.name, self.expr.replace("<syst>", '"sf"'))
            rdf._from = src
            if self.doSyst:
                src = rdf
                rdf=rdf.Vary( 
                    self.name,
                    self.expr.replace("<syst>", '""').replace(f"electronSF_reco_{self.era}", f"electronSF_reco_{self.era}_syst"),
                    variationTags=['up', 'down'], 
                    variationName=f"OVIEDO_TUTORIAL_el"
                )
                rdf._from = src
            return rdf
           
        
        except BaseException:
            print(f"ERROR attaching Define({self.name}, {self.expr}")
            raise
            
electronSF_reco_sfs = [ 
    ElectronRecoSFDefine(2, True, eras=["2022"]),
    ElectronRecoSFDefine(2, True, eras=["2022EE"])
]

electronSF_reco_sfs_tchannel = [ 
    ElectronRecoSFDefine(1, True, eras=["2022"]),
    ElectronRecoSFDefine(1, True, eras=["2022EE"])
]
