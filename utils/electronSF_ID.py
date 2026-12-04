import os
import ROOT

from CMGRDF.flow import Define, Vary
from CMGRDF.CorrectionlibFactory import CorrectionlibFactory
from CMGRDF import AddWeightUncertainty

class ElectronIDSFDefine( Define ):
    
    def __init__(self, nlep, doSyst, cutbased_id, **options):
        if len(options['eras']) != 1:
            raise RuntimeError("Can only use ElectronIDSFDefine for a single era")
        self.era=options['eras'][0]

        self.correctorNames = {
            "2022" : '"2022Re-recoBCD"',
            "2022EE" : '"2022Re-recoE+PromptFG"',
            "2023" : '"2023PromptC"',
            "2023BPix" : '"2023PromptD"',
        }

        super().__init__( 
            f"electronSF_weight_{nlep}l", 
            f"electronSF_{self.era}( LepTight_pt, LepTight_eta, LepTight_pdgId, {nlep}, <syst>, <ID>)".replace("<syst>", '"sf"').replace( "<ID>", f'"{cutbased_id}"' ),
            
            onData=False, 
            onDataDriven=False, 
            **options
        )


        self._fname = f"data/electronSF_{self.era}.json.gz"
        self._corrname = f"Electron-ID-SF" 
        self.doSyst=doSyst
        self._init = False

    def init( self ):

        electronCorrector = CorrectionlibFactory.loadCorrector( self._fname, self._corrname, check=True, compound=True )[0]

        if not hasattr(ROOT, f'electronSF_{self.era}'): # we may load this several time, one for each nlep
            
            
            ROOT.gInterpreter.Declare('''float  electronSF_<era>(const ROOT::RVec<float>& pts, const ROOT::RVec<float>& etas, const ROOT::RVec<float>& pdgids, int nlep, std::string syst, std::string cutbased_id  ){
        float sf=1.;
        
        for (int i=0; i < min(int(nlep), int(pts.size())); ++i){
            if ( TMath::Abs( pdgids[i] ) == 13) { continue; } // Do not consider muons for electron SFs
            sf*=<CORRID>->evaluate({<CORRECTORNAME>, syst, cutbased_id, etas[i], TMath::Max( float(15.1),TMath::Min(float(119.),float(pts[i])) )});
        }
        return sf;
}'''.replace( "<era>", self.era).replace( "<CORRID>", electronCorrector).replace("<CORRECTORNAME>", self.correctorNames[ self.era ] ))

            ROOT.gInterpreter.Declare('''ROOT::RVec<float> electronSF_<era>_syst( const ROOT::RVec<float>& pts, const ROOT::RVec<float>& etas, const ROOT::RVec<float>& pdgids, int nlep, std::string syst, std::string cutbased_id  ){
        ROOT::RVec<float> ret={1.,1.};
        ret[0]=electronSF_<era>(pts, etas, pdgids, nlep, syst+"up", cutbased_id);
        ret[1]=electronSF_<era>(pts, etas, pdgids, nlep, syst+"down", cutbased_id);
        return ret;
}
'''.replace( "<era>", self.era)) 
        self._init=True

    def _attach( self, rdf, withUncertainties):
        if not self._init:
            self.init()
        try:
            src = rdf
            #print(self.name)
            rdf=rdf.Define(self.name, self.expr.replace("<syst>", '"sf"'))
            rdf._from = src
            if self.doSyst and withUncertainties:
                src = rdf
                rdf=rdf.Vary( 
                    self.name,
                    self.expr.replace(f"electronSF_{self.era}", f"electronSF_{self.era}_syst"),
                    variationTags=['up', 'down'], 
                    variationName=f"OVIEDO_TUTORIAL_el"
                )
                rdf._from = src

            return rdf
           
        except BaseException:
            print(f"ERROR attaching Define({self.name}, {self.expr}")
            raise
            

electronSF_id_sfs = [ 
    ElectronIDSFDefine(2, True, eras=["2022"], cutbased_id = "Tight"), 
    ElectronIDSFDefine(2, True, eras=["2022EE"], cutbased_id = "Tight") 
]

electronSF_id_sfs_tchannel = [ 
    ElectronIDSFDefine(1, True, eras=["2022"], cutbased_id = "Tight"), 
    ElectronIDSFDefine(1, True, eras=["2022EE"], cutbased_id = "Tight") 
]
