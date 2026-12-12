import Lake
open Lake DSL

package «sun_bhanot_creutz_spinodal_lsi» where
  leanOptions := #[
    ⟨`warningAsError, true⟩
  ]

@[default_target]
lean_lib «SUNBhanotCreutzSpinodalLSI» where
