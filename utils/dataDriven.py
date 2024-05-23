import os
import ROOT

from CMGRDF.flow import Define
from CMGRDF.CorrectionlibFactory import CorrectionlibFactory
from CMGRDF.cms.eras import run2eras

class FlipRateDefine( Define ):
    def __init__(self, era, **options):
        super().__init__( "flip_rate_weight",
                          f"flip_weight_{era}( LepGood_pt[ iLepFO_Recl[0]], LepGood_eta[ iLepFO_Recl[0]], LepGood_pdgId[ iLepFO_Recl[0]], LepGood_conePt[ iLepFO_Recl[1]], LepGood_eta[ iLepFO_Recl[1]], LepGood_pdgId[ iLepFO_Recl[1]])",
                          onData=False, onDataDriven=True, **options)
        self.era=era
        self._init = False
        self._fname = f"data/flip_rates.json"
        self._corrname = f"flipRate_{era}"

    def init( self ):
        flipCorrector = CorrectionlibFactory.loadCorrector( self._fname, self._corrname, check=True )[0]

        ROOT.gInterpreter.Declare('''float flip_weight_<era>( const float pt1, const float eta1, const int pdgId1, const float pt2, const float eta2, const int pdgId2){
        if ( pdgId1 * pdgId2 > 0) return 0.;
        float thept1 = TMath::Min(float(199.), pt1);
        float thept2 = TMath::Min(float(199.), pt2);
        float theeta1= TMath::Abs(eta1);
        float theeta2= TMath::Abs(eta2);

        float fl1= (abs(pdgId1) == 11) ? <CORRID>->evaluate({thept1, theeta1}) : 0;
        float fl2= (abs(pdgId2) == 11) ? <CORRID>->evaluate({thept2, theeta2}) : 0;

        return fl1+fl2;
}'''.replace( "<era>", self.era).replace( "<CORRID>", flipCorrector))
        self._init=True

    def _attach( self, rdf):
        if not self._init:
            self.init()
        try:
            return rdf.Define(self.name, self.expr)
        except BaseException:
            print(f"ERROR attaching Define({self.name}, {self.expr}")
            raise
            
                                                            

class FakeRateDefine( Define ):
    def __init__(self, era, nlep, doSyst, **options):
        super().__init__( f"fake_rate_weight_{nlep}l",
                          f"fake_rate_weight_{nlep}l_{era}(" + ",".join( [f" LepGood_conePt[ iLepFO_Recl[{i}]], LepGood_eta[ iLepFO_Recl[{i}]], LepGood_pdgId[ iLepFO_Recl[{i}]], LepGood_isLepTight_Recl[ iLepFO_Recl[{i}]] " for i in range(nlep)] ) + ")",
                          onData=False, onDataDriven=True, onMC=True, **options)
        self.era=era if '2016' not in era else "2016APV_2016"
        self._init = False
        self.nlep = nlep
        self._fname = "data/fake_rates.json"
        self._corrname = f"fakeRate_{self.era}"
        self.doSyst=doSyst
        
    def init( self ):
        fakeRateCorrector = CorrectionlibFactory.loadCorrector( self._fname, self._corrname, check=True )[0]
        variations=[ 'norm', ['_up', '_down']] , [ 'be', ['_be1', '_be2']] , [ 'pt', ['_pt1', '_pt2']]
        if self.nlep == 2:
            # nominal 
            ROOT.gInterpreter.Declare('''float fake_rate_weight_2l_<era>( float l1pt, float l1eta, int l1pdgId, bool l1pass,
                                                                          float l2pt, float l2eta, int l2pdgId, bool l2pass){
    if (l1pass && l2pass) return 0;
    float ret = -1.0;
    if (!l1pass) { 
        float l1fr = <CORRID>->evaluate({TMath::Min(l1pt, float(99.)), TMath::Abs(l1eta), "", TMath::Abs(l1pdgId)});
        ret *= -l1fr/(1.0f-l1fr);
    }
    if (!l2pass) {
        float l2fr = <CORRID>->evaluate({TMath::Min(l2pt, float(99.)), TMath::Abs(l2eta), "", TMath::Abs(l2pdgId)});
        ret *= -l2fr/(1.0f-l2fr);
    }
    return ret;
}'''.replace( "<era>", self.era).replace( "<CORRID>", fakeRateCorrector))

            # systematics
            for name, var in variations:
                ROOT.gInterpreter.Declare('''ROOT::RVec<float> fake_rate_weight_2l_<era>_syst_<name>( float l1pt, float l1eta, int l1pdgId, bool l1pass,
                                                                                                      float l2pt, float l2eta, int l2pdgId, bool l2pass){

    std::vector<std::string> variations= {<variations>};
    ROOT::RVec<float> ret(variations.size());
    for (unsigned int ivar=0; ivar < variations.size(); ++ivar){
        if (l1pass && l2pass){
            ret[ivar]= 0.;
            continue;
        }
        ret[ivar] = -1.0;
        if (!l1pass) { 
            float l1fr = <CORRID>->evaluate({TMath::Min(l1pt, float(99.)), TMath::Abs(l1eta), variations[ivar], TMath::Abs(l1pdgId)});
            ret[ivar] *= -l1fr/(1.0f-l1fr);
        }
        if (!l2pass) {
            float l2fr = <CORRID>->evaluate({TMath::Min(l2pt, float(99.)), TMath::Abs(l2eta), variations[ivar], TMath::Abs(l2pdgId)});
            ret[ivar] *= -l2fr/(1.0f-l2fr);
        }
    }
    return ret;
}'''.replace( "<era>", self.era).replace( "<CORRID>", fakeRateCorrector).replace("<name>", name).replace("<variations>", ",".join([ '"%s"'%v for v in var] )))

        elif self.nlep == 3:
            # nominal 
            ROOT.gInterpreter.Declare('''float fake_rate_weight_3l_<era>( float l1pt, float l1eta, int l1pdgId, bool l1pass,
                                                                          float l2pt, float l2eta, int l2pdgId, bool l2pass,
                                                                          float l3pt, float l3eta, int l3pdgId, bool l3pass){
    if (l1pass && l2pass && l3pass) return 0;
    float ret = -1.0;
    if (!l1pass) { 
        float l1fr = <CORRID>->evaluate({TMath::Min(l1pt, float(99.)), TMath::Abs(l1eta), "", TMath::Abs(l1pdgId)});
        ret *= -l1fr/(1.0f-l1fr);
    }
    if (!l2pass) {
        float l2fr = <CORRID>->evaluate({TMath::Min(l2pt, float(99.)), TMath::Abs(l2eta), "", TMath::Abs(l2pdgId)});
        ret *= -l2fr/(1.0f-l2fr);
    }
    if (!l3pass) {
        float l3fr = <CORRID>->evaluate({TMath::Min(l3pt, float(99.)), TMath::Abs(l3eta), "", TMath::Abs(l3pdgId)});
        ret *= -l3fr/(1.0f-l3fr);
    }
    return ret;
}'''.replace( "<era>", self.era).replace( "<CORRID>", fakeRateCorrector))

            # systematics
            for name, var in variations:
                ROOT.gInterpreter.Declare('''ROOT::RVec<float> fake_rate_weight_3l_<era>_syst_<name>( float l1pt, float l1eta, int l1pdgId, bool l1pass,
                                                                                                      float l2pt, float l2eta, int l2pdgId, bool l2pass,
                                                                                                      float l3pt, float l3eta, int l3pdgId, bool l3pass){

    std::vector<std::string> variations= {<variations>};
    ROOT::RVec<float> ret(variations.size());

    for (unsigned int ivar=0; ivar < variations.size(); ++ivar){
        if (l1pass && l2pass && l3pass){
            ret[ivar]= 0.;
            continue;
        }
        ret[ivar] = -1.0;
        if (!l1pass) { 
            float l1fr = <CORRID>->evaluate({TMath::Min(l1pt, float(99.)), TMath::Abs(l1eta), variations[ivar], TMath::Abs(l1pdgId)});
            ret[ivar] *= -l1fr/(1.0f-l1fr);
        }
        if (!l2pass) {
            float l2fr = <CORRID>->evaluate({TMath::Min(l2pt, float(99.)), TMath::Abs(l2eta), variations[ivar], TMath::Abs(l2pdgId)});
            ret[ivar] *= -l2fr/(1.0f-l2fr);
        }
        if (!l3pass) {
            float l3fr = <CORRID>->evaluate({TMath::Min(l3pt, float(99.)), TMath::Abs(l3eta), "", TMath::Abs(l3pdgId)});
            ret[ivar] *= -l3fr/(1.0f-l3fr);
        }
    }
    return ret;
}'''.replace( "<era>", self.era).replace( "<CORRID>", fakeRateCorrector).replace("<name>", name).replace("<variations>", ",".join([ '"%s"'%v for v in var] )))


        else:
            raise NotImplementedError


        self._init=True

    def _attach( self, rdf):
        if not self._init:
            self.init()
        try:
            rdf= rdf.Define(self.name, self.expr)
            if self.doSyst:
                rdf= rdf.Vary( self.name, self.expr.replace( '(', '_syst_norm('), variationTags=["up", "down"], variationName='CMS_ttHl_FRx_norm')
                rdf= rdf.Vary( self.name, self.expr.replace( '(', '_syst_be(')  , variationTags=["up", "down"], variationName='CMS_ttHl_FRx_be')
                rdf= rdf.Vary( self.name, self.expr.replace( '(', '_syst_pt(')  , variationTags=["up", "down"], variationName='CMS_ttHl_FRx_pt')
            return rdf

        
        except BaseException:
            print(f"ERROR attaching Define({self.name}, {self.expr}")
            raise
            
                                                            
