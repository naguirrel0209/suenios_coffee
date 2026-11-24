export const product = {
  slug: 'suenos-acatenango-250g', name: 'Sueños Coffee · Acatenango', price: 25,
  grams: 250, image: '/assets/acatenango-lavado-250g.jpeg',
};
export const SQUARE_URL = 'https://checkout.square.site/merchant/ML49P66ME400T/checkout/V4V7Y5SQVEG3VO22PFGM6DI6';
export const INSTAGRAM_URL = 'https://www.instagram.com/suenoscoffeeshop/';
export const WHATSAPP_NUMBER = '16824301829';
export const CART_KEY = 'suenos-cart-v2';
export const legacySlugs = ['acatenango-sample-lot-01', 'acatenango-sample-lot-02', 'origins-antigua', 'origins-huehuetenango', 'reserve-microlot', 'reserve-barrel'];

export function quantityOf(value, allowEmpty = false) {
  const number = Number(value);
  return Number.isFinite(number) ? Math.min(99, Math.max(allowEmpty ? 0 : 1, Math.floor(number))) : allowEmpty ? 0 : 1;
}
export function restoreCart(raw) {
  try {
    const cart = JSON.parse(raw);
    if (!cart || cart.version !== 2) return {version: 2, quantity: 0, preference: 'v60'};
    return {version: 2, quantity: quantityOf(cart.quantity, true), preference: ['v60','french','espresso','drip','help'].includes(cart.preference) ? cart.preference : 'v60'};
  } catch {return {version: 2, quantity: 0, preference: 'v60'};}
}
export function whatsappUrl(message) {return `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(message)}`;}
export function orderMessage(quantity, preference, language = 'es') {
  const count = quantityOf(quantity);
  return language === 'es'
    ? `Hola Sueños Coffee, me interesa pedir ${count} frasco(s) de café en grano de ${product.grams} g a $${product.price} USD cada uno. Subtotal de productos: $${(count * product.price).toFixed(2)} USD. Mi preparación: ${preference}. Por favor confirma disponibilidad, envío, impuestos y total final.`
    : `Hello Sueños Coffee, I would like ${count} canister(s) of ${product.grams} g whole bean coffee at $${product.price} USD each. Product subtotal: $${(count * product.price).toFixed(2)} USD. My brew method: ${preference}. Please confirm availability, shipping, taxes and the final total.`;
}
export const services = [
  {name: 'Coffee Audit', price: '$450', unit: ['por ubicación','per location'], description: ['Diagnóstico de tu servicio de café y una hoja de ruta para mejorarlo.','An assessment of your coffee service and a roadmap for improvement.']},
  {name: 'Coffee Transformation', price: '$1,800', unit: ['desde · programa de 30 días','from · 30-day program'], description: ['Un programa para mejorar preparación, consistencia y experiencia.','A program to improve brewing, consistency and the guest experience.']},
  {name: 'Signature Experience', price: '$3,500', unit: ['desde · por proyecto','from · per project'], description: ['Un concepto sensorial de café diseñado para tu negocio.','A sensory coffee concept designed around your business.']},
  {name: 'Performance Partner', price: '$650', unit: ['desde · por mes','from · per month'], description: ['Seguimiento y calibración para acompañar a tu equipo.','Ongoing follow-up and calibration to support your team.']},
];
