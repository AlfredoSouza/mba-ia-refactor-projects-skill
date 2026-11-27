function controllers(services) {
  return {
    checkout: async (req, res) => res.status(200).json(await services.checkout(req.body)),
    financial: async (req, res) => res.json(await services.financial()),
    deleteUser: async (req, res) => res.send(await services.deleteUser(req.params.id)),
  };
}
module.exports = { controllers };
