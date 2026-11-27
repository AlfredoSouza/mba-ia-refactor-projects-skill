const { HttpError } = require('../middlewares/errors');

function settings(overrides = {}) {
  const config = {
    port: Number(process.env.PORT || 3000),
    host: process.env.HOST || '127.0.0.1',
    adminToken: process.env.ADMIN_TOKEN,
    seed: process.env.DEMO_SEED === '1',
    seedPassword: process.env.DEMO_PASSWORD,
    databasePath: process.env.DATABASE_PATH || ':memory:',
    logger: { info: message => console.info(message) },
    ...overrides,
  };
  if (!config.adminToken || typeof config.adminToken !== 'string') throw new Error('ADMIN_TOKEN is required');
  if (config.seed && !config.seedPassword) throw new Error('DEMO_PASSWORD is required with DEMO_SEED=1');
  if (!Number.isInteger(config.port) || config.port < 0 || config.port > 65535) throw new HttpError(400, 'Invalid PORT');
  return config;
}
module.exports = { settings };
