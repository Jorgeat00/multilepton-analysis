import os
import ROOT

from CMGRDF.flow import Define
from CMGRDF.CorrectionlibFactory import CorrectionlibFactory
from CMGRDF.cms.eras import run2eras

era_mapping = {
    "2022"   :  "2022_Summer22",
    "2022EE" :  "2022_Summer22EE",
}
    

class BTagSFFixedWPDefine( Define ):
    def __init__(self, era, doSyst, jetCol="SelJet", disc="btagDeepFlavB", disc_json='deepJet',  **options):
        super().__init__( "btagSF_fixedWP",
                          f"btagSF_fixedWP_<era>( {jetCol}_hadronFlavour, {jetCol}_pt, {jetCol}_eta, {jetCol}_{disc}, <syst>, <syst_flavor> )",
                          onData=False, onDataDriven=False, **options)

        self.era=era
        self._fname = f"/cvmfs/cms.cern.ch/rsync/cms-nanoAOD/jsonpog-integration/POG/BTV/{era_mapping[self.era]}/btagging.json.gz"
        self._fname_eff = f"data/btagging_eff_{era}.json.gz"
        self.disc_json=disc_json
        self.doSyst=doSyst
        self._init=False


    def init( self ):
        btagSF_heavy = CorrectionlibFactory.loadCorrector( self._fname    , f"{self.disc_json}_comb" , check=True)[0]
        btagSF_light = CorrectionlibFactory.loadCorrector( self._fname    , f"{self.disc_json}_light", check=True)[0]
        btag_wps     = CorrectionlibFactory.loadCorrector( self._fname    , f"{self.disc_json}_wp_values", check=True)[0]
        eff_corr     = CorrectionlibFactory.loadCorrector( self._fname_eff, f"btageff", check=True)[0]

        # hardcoded to correct loose and medium. Can surely be done more general  
        to_declare='''float btagSF_fixedWP_<era>( const ROOT::RVec<int>& flavs, const ROOT::RVec<float>& pts, const ROOT::RVec<float>& etas, ROOT::RVec<float>& disc, std::string syst, std::string syst_flavor){
        float numerator=1.; float denominator=1.;
        vector<double> wp_s = { <CORRID_WP>->evaluate({"L"}),<CORRID_WP>->evaluate({"M"})};

        for (int ijet=0; ijet<flavs.size(); ++ijet){

            auto corr_set = (flavs[ijet] >= 4) ? <CORRID_H> : <CORRID_L>;
            std::string thesyst = syst;
            if (syst_flavor == "light" && flavs[ijet] >= 4) thesyst = "central";
            else if (syst_flavor == "heavy" && flavs[ijet] < 4) thesyst = "central";

            if (disc[ijet] < wp_s[0]){  // fails loose
                float sf = corr_set->evaluate({thesyst, "L", flavs[ijet], TMath::Abs( etas[ijet] ), pts[ijet]});
                numerator  *= 1-<CORRID_EFF>->evaluate({"L", flavs[ijet], TMath::Abs(etas[ijet]), TMath::Min( float(999.), pts[ijet])});
                denominator*= 1-<CORRID_EFF>->evaluate({"L", flavs[ijet], TMath::Abs(etas[ijet]), TMath::Min( float(999.), pts[ijet])})*sf;
            }
            else if (disc[ijet] < wp_s[1]){ // passes loose, fails medium
                float sf_l = corr_set->evaluate({thesyst, "L", flavs[ijet], TMath::Abs( etas[ijet] ), pts[ijet]});
                float sf_m = corr_set->evaluate({thesyst, "M", flavs[ijet], TMath::Abs( etas[ijet] ), pts[ijet]});
                numerator   *= <CORRID_EFF>->evaluate({"M", flavs[ijet], TMath::Abs(etas[ijet]), TMath::Min( float(999.), pts[ijet])})-<CORRID_EFF>->evaluate({"L", flavs[ijet], TMath::Abs(etas[ijet]), TMath::Min( float(999.), pts[ijet])}); 
                denominator *= <CORRID_EFF>->evaluate({"M", flavs[ijet], TMath::Abs(etas[ijet]), TMath::Min( float(999.), pts[ijet])})*sf_m-<CORRID_EFF>->evaluate({"L", flavs[ijet], TMath::Abs(etas[ijet]), TMath::Min( float(999.), pts[ijet])})*sf_l; 
            } 
            else{ // passes medium. dont correct for the tight here, but could be extended
                float sf_m = corr_set->evaluate({thesyst, "M", flavs[ijet], TMath::Abs( etas[ijet] ), pts[ijet]});
                numerator   *= <CORRID_EFF>->evaluate({"M", flavs[ijet], TMath::Abs(etas[ijet]), TMath::Min( float(999.), pts[ijet])}); 
                denominator *= <CORRID_EFF>->evaluate({"M", flavs[ijet], TMath::Abs(etas[ijet]), TMath::Min( float(999.), pts[ijet])})*sf_m; 
            }

        }
        return numerator/denominator;
}'''.replace( "<CORRID_EFF>", eff_corr).replace( "<CORRID_WP>", btag_wps).replace( "<CORRID_H>", btagSF_heavy).replace( "<CORRID_L>", btagSF_light).replace("<era>", self.era)
        ROOT.gInterpreter.Declare(to_declare )

        ROOT.gInterpreter.Declare( '''ROOT::RVecF btagSF_fixedWP_<era>_syst( const ROOT::RVec<int>& flavs, const ROOT::RVec<float>& pts, const ROOT::RVec<float>& etas, ROOT::RVec<float>& disc, std::string syst, std::string syst_flavor){
        ROOT::RVecF ret={1.,1.};
        ret[0]=btagSF_fixedWP_<era>( flavs, pts, etas, disc, "up"   + syst, syst_flavor);
        ret[1]=btagSF_fixedWP_<era>( flavs, pts, etas, disc, "down" + syst, syst_flavor);
        return ret;
}'''.replace("<era>", self.era))
        
        self._init=True

    def _attach( self, rdf):
        if not self._init:
            self.init()
        try:
            rdf=rdf.Define(self.name, self.expr.replace("<syst>", '"central"').replace("<syst_flavor>", '""').replace("<era>", self.era))
            if self.doSyst:
                
                for flavor,systs in [ ('heavy', ['_correlated', "_uncorrelated"]), ( 'light', [ ""])]:
                    for syst in systs:
                        rdf=rdf.Vary( self.name,
                                      self.expr.replace("<era>", f"{self.era}_syst").replace( "<syst_flavor>",f'"{flavor}"').replace("<syst>", f'"{syst}"'),
                                      variationTags=['up', 'down'], variationName=f"CMS_eff_ttHbtag_{syst}_{flavor}")
            return rdf
           
        
        except BaseException:
            print(f"ERROR attaching Define({self.name}, {self.expr}")
            raise

