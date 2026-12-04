import os
import ROOT

from CMGRDF.flow import Define, Vary
from CMGRDF.CorrectionlibFactory import CorrectionlibFactory
from CMGRDF.cms.eras import run2eras, run3eras
from CMGRDF import AddWeightUncertainty


class muonISOSFDefine( Define ):
    
    def __init__(self, nlep, doSyst, **options):
        if len(options['eras']) != 1:
            raise RuntimeError("Can only use muonISOSFDefine for a single era")
        self.era=options['eras'][0]

        super().__init__( 
            f"muonSF_iso_weight_{nlep}l",
            f"muonSF_iso_{self.era}( LepTight_pt, LepTight_eta, LepTight_pdgId, {nlep}, <syst>)",
            onData=False, 
            onDataDriven=False, 
            **options
        )

        self._fname = f"data/muonSF_Z_{self.era}.json.gz"
        

        self._corrname = f"NUM_TightPFIso_DEN_TightID" 
        
        self.doSyst=doSyst
        self._init = False

    def init( self ):

        leptonCorrector = CorrectionlibFactory.loadCorrector( self._fname, self._corrname, check=True)[0]

        if not hasattr(ROOT, f'muonSF_iso_{self.era}'): # we may load this several time, one for each nlep
            
            
            ROOT.gInterpreter.Declare('''float  muonSF_iso_<era>(const ROOT::RVec<float>& pts, const ROOT::RVec<float>& etas, const ROOT::RVec<int>& pdgIds, int nlep, std::string syst  ){
        float sf=1.;
        
        for (int i=0; i < min(int(nlep), int(pdgIds.size())); ++i){
            if ( TMath::Abs(pdgIds[i]) == 11) { continue; } // Do not apply muon SFs to electrons.
            sf*=<CORRID>->evaluate({etas[i], pts[i], syst});
        }
        return sf;
}'''.replace( "<era>", self.era).replace( "<CORRID>", leptonCorrector))

            ROOT.gInterpreter.Declare('''ROOT::RVec<float> muonSF_iso_<era>_syst( const ROOT::RVec<float>& pts, const ROOT::RVec<float>& etas, const ROOT::RVec<int>& pdgIds, int nlep, std::string syst  ){
        ROOT::RVec<float> ret={1.,1.};
        ret[0]=muonSF_iso_<era>(pts,etas,pdgIds,nlep,"systup");
        ret[1]=muonSF_iso_<era>(pts,etas,pdgIds,nlep,"systdown");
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
            #print('muon corrections')
            rdf=rdf.Define(self.name, self.expr.replace("<syst>", '"nominal"'))
            rdf._from = src
            if self.doSyst:
                src = rdf
                rdf=rdf.Vary( 
                    self.name,
                    self.expr.replace("<syst>", '"nominal"').replace(f"muonSF_iso_{self.era}", f"muonSF_iso_{self.era}_syst"),
                    variationTags=['up', 'down'], variationName=f"CMS_iso_mu"
                )
                rdf._from = src

            return rdf
           
        except BaseException:
            print(f"ERROR attaching Define({self.name}, {self.expr}")
            raise

muonSF_iso_sfs = [ 
    muonISOSFDefine(2, True, eras=["2022"]), 
    muonISOSFDefine(2, True, eras=["2022EE"]),
    muonISOSFDefine(2, True, eras=["2023"]),
    muonISOSFDefine(2, True, eras=["2023BPix"]),  
]

muonSF_iso_sfs_tchannel = [ 
    muonISOSFDefine(1, True, eras=["2022"]), 
    muonISOSFDefine(1, True, eras=["2022EE"]) 
]
