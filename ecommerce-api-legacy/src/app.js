const express = require('express');
const { settings } = require('./config/settings');
const { openDatabase } = require('./database');
const { controllers } = require('./controllers');
const { checkoutService } = require('./services/checkout');
const { financialService } = require('./services/financial');
const { userService } = require('./services/users');
const { routes } = require('./routes');
const { errorHandler } = require('./middlewares/errors');
const paymentSimulator = require('./adapters/paymentSimulator');

async function createApp(overrides = {}) {
  const config = settings(overrides);
  const database = await openDatabase(config);
  const app = express();
  app.disable('x-powered-by');
  app.use(express.json({ limit: '32kb' }));
  const controller = controllers({
    checkout: checkoutService(database, overrides.paymentSimulator || paymentSimulator, config.logger),
    financial: financialService(database),
    deleteUser: userService(database),
  });
  app.use('/api', routes(controller, config.adminToken));
  app.use((req, res) => res.status(404).send('Não encontrado'));
  app.use(errorHandler);
  app.locals.database = database;
  app.locals.config = config;
  return app;
}
module.exports = { createApp };
if (require.main === module) require('./server').start().catch(() => { console.error('Falha ao iniciar a aplicação'); process.exitCode = 1; });
