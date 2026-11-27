// Deliberately local: no gateway, network request or real payment.
function authorize(card) { return card.startsWith('4') ? 'PAID' : 'DENIED'; }
module.exports = { authorize };
