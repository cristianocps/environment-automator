import { createStore } from 'vuex'
import auth from './store/modules/auth'
import software from './store/modules/software'
import configuration from './store/modules/configuration'
import installation from './store/modules/installation'

export default createStore({
  modules: {
    auth,
    software,
    configuration,
    installation
  },
  strict: import.meta.env.DEV
})
