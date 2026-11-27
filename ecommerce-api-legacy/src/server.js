const { createApp } = require('./app');
async function start() {
  const app = await createApp();
  const config = app.locals.config;
  const server = app.listen(config.port, config.host, () => console.info('LMS API ready'));
  server.on('error', async () => { await app.locals.database.close(); process.exitCode = 1; });
  const stop = () => server.close(async () => { await app.locals.database.close(); });
  process.once('SIGINT', stop);
  process.once('SIGTERM', stop);
  return server;
}
module.exports = { start };
if (require.main === module) start().catch(() => { console.error('Falha ao iniciar a aplicação'); process.exitCode = 1; });
