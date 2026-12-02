#include <ROOT/RVec.hxx>

// LepGood_pdgId, LepGood_pt, LepGood_eta + LepGood_deltaEtaSC, LepGood_tightId, LepGood_cutBased, LepGood_dxy, LepGood_dz
ROOT::RVec<bool> isTight_tutorial( 
        const ROOT::RVec<int>& pdgId, 
        const ROOT::RVec<float>&  pt,
        const ROOT::RVec<float>& eta, 
        const ROOT::RVec<bool>& muon_tightId, 
        const ROOT::RVec<float>& muon_pfRelIso04_all, 
        const ROOT::RVec<int>& electron_cutBase,
        const ROOT::RVec<float>& dxy,
        const ROOT::RVec<float>& dz
    ) {

    auto mask_el = (abs(pdgId) == 11) & 
            (
                (pt > 20) & 
                (eta < 2.4) & 
                (electron_cutBase == 4) & 
                (
                    // Barrel region (|eta| < 1.44)           Endcap region (|eta| > 1.44)
                    (eta < 1.44 & (dz < 0.10 & dxy < 0.05)) | (eta > 1.44 & (dz < 0.20 & dxy < 0.10))
                    
                )
            );

    auto mask_mu = (abs(pdgId) == 13) & 
            ( 
                (pt > 20) & 
                (eta < 2.4) & 
                (muon_tightId) & 
                //(dz < 0.10 & dxy < 0.05) &
                (muon_pfRelIso04_all < 0.15)
            );
        
    auto mask = ( mask_el | mask_mu );
    return mask;
}
