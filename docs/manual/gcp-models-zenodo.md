# GCP individual model files on Zenodo

These monthly 0.5° OpenBench grids derive from the [GCP wetland methane synthesis v2](https://doi.org/10.5281/zenodo.17427197).
The collection includes 21 model and forcing combinations. CRU files cover 2000–2020 and GSWP3 files cover 2000–2019. [Concept DOI](https://doi.org/10.5281/zenodo.24824771) · [Version 1.0.1](https://doi.org/10.5281/zenodo.24987695)

Set the same Concept DOI for each selected dataset and evaluation variable.
OpenBench looks up each combination by its registered name and pins the
selected version for resume.

```yaml
reference:
  Wetland_Methane_Emission: [GCP-CLASSIC-CRU_LowRes, GCP-JSBACH-CRU_LowRes]
  zenodo:
    GCP-CLASSIC-CRU_LowRes:
      variables:
        Wetland_Methane_Emission:
          concept_doi: https://doi.org/10.5281/zenodo.24824771
    GCP-JSBACH-CRU_LowRes:
      variables:
        Wetland_Methane_Emission:
          concept_doi: https://doi.org/10.5281/zenodo.24824771
```

To pin the original version, use record ID 24824773 and the filename, byte count
and SHA-256 for one file in the [single-file configuration example](../../README.md#download-missing-references-from-zenodo).
The three combinations with methane emission only have one entry each.

| Dataset | Evaluation variable | Filename | Size (bytes) | SHA-256 |
| --- | --- | --- | ---: | --- |
| `GCP-CLASSIC-CRU_LowRes` | Wetland_Methane_Emission | `GCP-CLASSIC-CRU_FCH4.nc` | 7824241 | `b53bac49a2ed1971c9f2bf6f80e8ef50b8a1cb0025a7df876cb2450d8c42302c` |
| `GCP-CLASSIC-CRU_LowRes` | Wetland_Fraction | `GCP-CLASSIC-CRU_fw.nc` | 7816518 | `015f78202654e7cb6840efa8f871e66802876ffbbae7bb754ca2407a285fa77a` |
| `GCP-ISAM-GSWP3_LowRes` | Wetland_Methane_Emission | `GCP-ISAM-GSWP3_FCH4.nc` | 24969189 | `f0867b872f97f50401e17bdc9792df23b6322e0c5a6f7ab80125f5e868729746` |
| `GCP-JSBACH-CRU_LowRes` | Wetland_Methane_Emission | `GCP-JSBACH-CRU_FCH4.nc` | 14620649 | `5a734f8e0d6873fee2364e0f57fb5cb1864e5b56d6a44c36ac437bc947825561` |
| `GCP-JSBACH-CRU_LowRes` | Wetland_Fraction | `GCP-JSBACH-CRU_fw.nc` | 11189974 | `eed5fa6f6aa6ea16414f4565fde2c80913040c69aed84f007ac2d55443248edf` |
| `GCP-ISAM-CRU_LowRes` | Wetland_Methane_Emission | `GCP-ISAM-CRU_FCH4.nc` | 26249311 | `7f3a235879a9c04ca0a3f35ca64e4ee2e3edf8a129f5e05bec9258d03444fdbc` |
| `GCP-JSBACH-GSWP3_LowRes` | Wetland_Methane_Emission | `GCP-JSBACH-GSWP3_FCH4.nc` | 14888291 | `3edf6857ae246a99c45e69d5f63141404f6bf88cf03902a6c26ff6fc75c28b91` |
| `GCP-JSBACH-GSWP3_LowRes` | Wetland_Fraction | `GCP-JSBACH-GSWP3_fw.nc` | 12032059 | `d84a2a11524fc2e4016e2050cbe9ef568c7c87f27dbe7a2dbc43e34025782324` |
| `GCP-VISIT-GSWP3_LowRes` | Wetland_Methane_Emission | `GCP-VISIT-GSWP3_FCH4.nc` | 31178402 | `3433c48bcc9dba18520f8cd2ae402094146e5990c16946b094ace2db2415fd04` |
| `GCP-ORCHIDEE-CRU_LowRes` | Wetland_Methane_Emission | `GCP-ORCHIDEE-CRU_FCH4.nc` | 19933449 | `f993c81c4b3c3d7c37548bf361a48f58c0de67963618a47b41dd495e8555e4c9` |
| `GCP-ORCHIDEE-CRU_LowRes` | Wetland_Fraction | `GCP-ORCHIDEE-CRU_fw.nc` | 21006776 | `d1fb932001098457257025052459557bca0e8180067a059b39a9fa2105ab667e` |
| `GCP-ORCHIDEE-GSWP3_LowRes` | Wetland_Methane_Emission | `GCP-ORCHIDEE-GSWP3_FCH4.nc` | 20028324 | `108a6665381069a6b46a89cc1218848ac1d5cebcd20a66b4a86464db0048b0d4` |
| `GCP-ORCHIDEE-GSWP3_LowRes` | Wetland_Fraction | `GCP-ORCHIDEE-GSWP3_fw.nc` | 21047503 | `abf14c366e520624116fa5458270601480fd38ff2bb9159a915971d61d963487` |
| `GCP-SDGVM-GSWP3_LowRes` | Wetland_Methane_Emission | `GCP-SDGVM-GSWP3_FCH4.nc` | 17895230 | `144460523d02581457e758108654401c4cc30af3c7643b168ff73012e5f5c45c` |
| `GCP-SDGVM-GSWP3_LowRes` | Wetland_Fraction | `GCP-SDGVM-GSWP3_fw.nc` | 24966972 | `0b5b82d80a8c02b48d8f885a97f600c205742d702d84dca2ee5e9d81bc15a8da` |
| `GCP-SDGVM-CRU_LowRes` | Wetland_Methane_Emission | `GCP-SDGVM-CRU_FCH4.nc` | 18476702 | `39809ae6427eddd2e72e9f115d95f8bbe614c4383be63b4c02fa70bf6e3e3d60` |
| `GCP-SDGVM-CRU_LowRes` | Wetland_Fraction | `GCP-SDGVM-CRU_fw.nc` | 24768981 | `881fb97ab93dc0a3a99656530f65a388149b811e7f2b6edc95217c5559dabae2` |
| `GCP-LPJ-MPI-GSWP3_LowRes` | Wetland_Methane_Emission | `GCP-LPJ-MPI-GSWP3_FCH4.nc` | 23069271 | `2045911e3e1e4f837a8232b8e5451d6ade95d44f6aff7595153dc3470b4e42e3` |
| `GCP-LPJ-MPI-GSWP3_LowRes` | Wetland_Fraction | `GCP-LPJ-MPI-GSWP3_fw.nc` | 23187462 | `71dc41c6afac673b76c7edfa87af8bb8b3036504cd7748501556f6c16f284ae6` |
| `GCP-LPJ-MPI-CRU_LowRes` | Wetland_Methane_Emission | `GCP-LPJ-MPI-CRU_FCH4.nc` | 24202667 | `15f5451d322f0bb29c5c5ab89031fbd37e11f6d9b0637c6eee2514de03bbb827` |
| `GCP-LPJ-MPI-CRU_LowRes` | Wetland_Fraction | `GCP-LPJ-MPI-CRU_fw.nc` | 24444977 | `aa087d5b6d9ced0ccca17b6ea4dfe487012f8dc9cb880ab44c04d4b376c97c5e` |
| `GCP-VISIT-CRU_LowRes` | Wetland_Methane_Emission | `GCP-VISIT-CRU_FCH4.nc` | 33246364 | `29efcbcc2e1b1442173ac1beb75733fc2b85bf2d5532b25599deba289040b3a0` |
| `GCP-VISIT-CRU_LowRes` | Wetland_Fraction | `GCP-VISIT-CRU_fw.nc` | 25580749 | `59e232b513135325d61ed21462c50f94b80600751c3c7ec010331ba68020f5f5` |
| `GCP-JULES-GSWP3_LowRes` | Wetland_Methane_Emission | `GCP-JULES-GSWP3_FCH4.nc` | 36851510 | `c7c6de76772c3060142e3a71ccd548bfe685f075c7d71559add8743103994685` |
| `GCP-JULES-GSWP3_LowRes` | Wetland_Fraction | `GCP-JULES-GSWP3_fw.nc` | 46174850 | `66441f98387611c90b6230f1742779c99dd2e8f8dc3ea9431e607506c60fd77c` |
| `GCP-JULES-CRU_LowRes` | Wetland_Methane_Emission | `GCP-JULES-CRU_FCH4.nc` | 38581691 | `0685ee730e1314f56bf200e8452143d4a83935cfbcb28bbeb69ef77e645c7a5c` |
| `GCP-JULES-CRU_LowRes` | Wetland_Fraction | `GCP-JULES-CRU_fw.nc` | 48682223 | `aa71bb942eeabe0d8cba51ea5900699b95cb1cb7893448c9100f885e158834ce` |
| `GCP-LPJ-wsl-GSWP3_LowRes` | Wetland_Methane_Emission | `GCP-LPJ-wsl-GSWP3_FCH4.nc` | 47458562 | `8f7e135a0371d243e5a7f975442e3c275c52ed7ccfc82d7db98f8d39c51a0bba` |
| `GCP-LPJ-wsl-GSWP3_LowRes` | Wetland_Fraction | `GCP-LPJ-wsl-GSWP3_fw.nc` | 47644561 | `1c9854ecb84780f82e30d708605f0b8c0346ed63d74c5a147bdec3f00a270ada` |
| `GCP-LPJ-wsl-CRU_LowRes` | Wetland_Methane_Emission | `GCP-LPJ-wsl-CRU_FCH4.nc` | 48303787 | `2f7ff7e8f54836a667fc5d2ca4d386ed894084691b10d4af3067c6c4f983530a` |
| `GCP-LPJ-wsl-CRU_LowRes` | Wetland_Fraction | `GCP-LPJ-wsl-CRU_fw.nc` | 49967962 | `76f0118205e9dbc31788bfe63edb79e811968c8af4e75a23875795aa609fced6` |
| `GCP-ELM-GSWP3_LowRes` | Wetland_Methane_Emission | `GCP-ELM-GSWP3_FCH4.nc` | 56053677 | `c07bf8ea2b1e3ccccff851880d40f86665fceabbe376792a8a6fccee34e2ad5e` |
| `GCP-ELM-GSWP3_LowRes` | Wetland_Fraction | `GCP-ELM-GSWP3_fw.nc` | 54161258 | `394a344b68075e7c7ef1bc2e263b0379d5ff81e8304e658182b885202a7ab160` |
| `GCP-LPX-Bern-GSWP3_LowRes` | Wetland_Methane_Emission | `GCP-LPX-Bern-GSWP3_FCH4.nc` | 57337144 | `62783ae620a19b7da7cb251e9ae6f24a3d01d2819bcf1ea7946e4eec28c61a6d` |
| `GCP-LPX-Bern-GSWP3_LowRes` | Wetland_Fraction | `GCP-LPX-Bern-GSWP3_fw.nc` | 53451918 | `85b2932c4be0ba654504fb806474354d6ad8fed999c510982070b5e00015d442` |
| `GCP-ELM-CRU_LowRes` | Wetland_Methane_Emission | `GCP-ELM-CRU_FCH4.nc` | 58848867 | `2cecb497bc3ccab6efab79cc6e08c5670b9ce9075e7a01c0b8f11856455a580d` |
| `GCP-ELM-CRU_LowRes` | Wetland_Fraction | `GCP-ELM-CRU_fw.nc` | 55998025 | `a4b11e56070731b2222f41b4a08cfd145b64e4c951b2c23b21e5d603176b1848` |
| `GCP-LPX-Bern-CRU_LowRes` | Wetland_Methane_Emission | `GCP-LPX-Bern-CRU_FCH4.nc` | 59738007 | `80e2ce7ce6871399d5a6e2db4b3f96ac1eeb59b792719f3abf5328f8ee943ddb` |
| `GCP-LPX-Bern-CRU_LowRes` | Wetland_Fraction | `GCP-LPX-Bern-CRU_fw.nc` | 56310762 | `eaea9575e05f01c36a307f6c44bec9f504c93e68ed830e6cfe780447634a2443` |
