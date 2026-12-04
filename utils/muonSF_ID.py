import os
import ROOT

from CMGRDF.flow import Define, Vary
from CMGRDF.CorrectionlibFactory import CorrectionlibFactory
from CMGRDF.cms.eras import run2eras, run3eras
from CMGRDF import AddWeightUncertainty


class muonIDSFDefine( Define ):
    
    def __init__(self, nlep, doSyst, **options):
        if len(options['eras']) != 1:
            raise RuntimeError("Can only use muonIDSFDefine for a single era")
        self.era=options['eras'][0]

        super().__init__( 
            f"muonSF_weight_{nlep}l",
            f"muonSF_{self.era}( LepTight_pt, LepTight_eta, LepTight_pdgId, {nlep}, <syst>)",
            onData=False, 
            onDataDriven=False, 
            **options
        )

        self._fname = f"data/muonSF_Z_{self.era}.json.gz"
        

        self._corrname = f"NUM_TightID_DEN_TrackerMuons" 
        
        self.doSyst=doSyst
        self._init = False

    def init( self ):

        leptonCorrector = CorrectionlibFactory.loadCorrector( self._fname, self._corrname, check=True)[0]

        if not hasattr(ROOT, f'muonSF_{self.era}'): # we may load this several time, one for each nlep
            
            
            ROOT.gInterpreter.Declare('''float  muonSF_<era>(const ROOT::RVec<float>& pts, const ROOT::RVec<float>& etas, const ROOT::RVec<int>& pdgIds, int nlep, std::string syst  ){
        float sf=1.;
        
        for (int i=0; i < min(int(nlep), int(pdgIds.size())); ++i){
            if ( TMath::Abs(pdgIds[i]) == 11) { continue; } // Do not apply muon SFs to electrons.
            sf*=<CORRID>->evaluate({etas[i], pts[i], syst});
        }
        return sf;
}'''.replace( "<era>", self.era).replace( "<CORRID>", leptonCorrector))

            ROOT.gInterpreter.Declare('''ROOT::RVec<float> muonSF_<era>_syst( const ROOT::RVec<float>& pts, const ROOT::RVec<float>& etas, const ROOT::RVec<int>& pdgIds, int nlep, std::string syst  ){
        ROOT::RVec<float> ret={1.,1.};
        ret[0]=muonSF_<era>(pts,etas,pdgIds,nlep,"systup");
        ret[1]=muonSF_<era>(pts,etas,pdgIds,nlep,"systdown");
        return ret;
}
'''.replace( "<era>", self.era)) 
        self._init=True

    def _attach( self, rdf, withUncertainties):
        if not self._init:
            self.init()
        try:
            src = rdf
            rdf=rdf.Define(self.name, self.expr.replace("<syst>", '"nominal"'))
            rdf._from = src
            if self.doSyst and withUncertainties:
                src = rdf
                rdf=rdf.Vary( 
                    self.name,
                    self.expr.replace("<syst>", '"nominal"').replace(f"muonSF_{self.era}", f"muonSF_{self.era}_syst"),
                    variationTags=['up', 'down'], variationName=f"CMS_eff_mu"
                )
                rdf._from = src

            return rdf
           
        except BaseException:
            print(f"ERROR attaching Define({self.name}, {self.expr}")
            raise
            

muonSF_id_sfs = [ 
    muonIDSFDefine(2, True, eras=["2022"]), 
    muonIDSFDefine(2, True, eras=["2022EE"]),
    muonIDSFDefine(2, True, eras=["2023"])
]

muonSF_id_sfs_tchannel = [ 
    muonIDSFDefine(1, True, eras=["2022"]), 
    muonIDSFDefine(1, True, eras=["2022EE"]) 
]
