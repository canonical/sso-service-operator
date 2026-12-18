# Changelog

## [0.2.0](https://github.com/canonical/sso-service-operator/compare/v0.1.1...v0.2.0) (2026-12-18)


### Features

* add actions for managing connections, policies and domains ([3e5c30a](https://github.com/canonical/sso-service-operator/commit/3e5c30a495eb2af03fb6c6fd964ea7548908288b))
* add actions for managing connections, policies and domains ([#6](https://github.com/canonical/sso-service-operator/issues/6)) ([514dee0](https://github.com/canonical/sso-service-operator/commit/514dee091f86605ecc9c4155f861b91d543dff01))


### Bug Fixes

* ask for the actions' token through the workload's proxy ([2903d08](https://github.com/canonical/sso-service-operator/commit/2903d082afd2abc80ede78001bf79501c527e577))
* ignore the environment's proxy and refuse an unusable management token ([12352ac](https://github.com/canonical/sso-service-operator/commit/12352acf1d2bcab5cd741f27fb61e3ba14d69d8e))
* log why an action has no management token ([ce94282](https://github.com/canonical/sso-service-operator/commit/ce94282d1836e9addaf27cfc68446672e7829eb4))

## [0.1.1](https://github.com/canonical/sso-service-operator/compare/v0.1.0...v0.1.1) (2026-12-15)


### Bug Fixes

* update charm dependent libs ([56306c7](https://github.com/canonical/sso-service-operator/commit/56306c70caa2e691b543392bf10e4ae4a24a8932))

## 0.1.0 (2026-12-07)


### Features

* add the sso-service charm ([63d239a](https://github.com/canonical/sso-service-operator/commit/63d239a52d117fd48e3e0ef91769a2f222d7a713))
* add the sso-service charm ([#4](https://github.com/canonical/sso-service-operator/issues/4)) ([921eaaf](https://github.com/canonical/sso-service-operator/commit/921eaaf2b10d009d2058ae4fe507167e274be0c2))
* pass an HTTP proxy to the workload ([ab0ed98](https://github.com/canonical/sso-service-operator/commit/ab0ed982513adfe0d9e6b74b247901eaf28902f8))


### Bug Fixes

* **deps:** update dependency cosl to ~=1.12.1 ([5e4630a](https://github.com/canonical/sso-service-operator/commit/5e4630a22f0124186147bd120e602875dc7cfec1))
* **deps:** update dependency cosl to ~=1.12.1 ([#9](https://github.com/canonical/sso-service-operator/issues/9)) ([5580da7](https://github.com/canonical/sso-service-operator/commit/5580da746641099e3fc3131a0edb46207451b8da))
* follow the service's new names of the VerifyAttempt metrics ([cfd63fc](https://github.com/canonical/sso-service-operator/commit/cfd63fc61569c4c83d9359f1f9b29002cf502bc4))
* give the service time to drain before Pebble kills it ([7f8e9dc](https://github.com/canonical/sso-service-operator/commit/7f8e9dc522b7a142ccbd7de1008d270224896ea6))
* read CA certificates and tracing endpoints from the providers' data ([6f7393d](https://github.com/canonical/sso-service-operator/commit/6f7393da2d0509dc4532fc042953ef3de80bcdcf))
* read the CA certificates through the released interface library ([8d1ddaf](https://github.com/canonical/sso-service-operator/commit/8d1ddaf8b525e5f6f11661701e7b4394e506efba))
