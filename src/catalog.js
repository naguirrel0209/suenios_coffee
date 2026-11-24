import {product} from './commerce.js';

// Facts transcribed from the supplied packaging, not inferred from its appearance.
// A missing price means inquiry only; Square is configured for the original product.
export const coffees = [
  {
    ...product, name: 'Acatenango · Lavado', nameEn: 'Acatenango · Washed', region: 'Acatenango',
    collection: 'Signature Collection', variety: 'Bourbon, Catuai, Caturra', altitude: 1800,
    process: ['Lavado', 'Washed'], roast: ['Medio', 'Medium'],
    notes: ['Chocolate, caramelo, nuez y cítricos', 'Chocolate, caramel, nut and citrus'],
    images: [product.image, '/assets/canister-250.jpg'],
    sourcePhotos: ['b3.jpeg'],
  },
  {
    slug: 'acatenango-natural-125g', name: 'Acatenango · Natural', region: 'Acatenango',
    collection: 'Sueños Coffee', variety: 'Bourbon, Catuai, Caturra', altitude: 1800,
    process: ['Natural', 'Natural'], roast: ['Medio', 'Medium'], grams: 125, price: null,
    notes: null,
    image: '/assets/acatenango-natural-125g.jpeg',
    images: ['/assets/acatenango-natural-125g.jpeg', '/assets/canister-125.jpg'],
    sourcePhotos: ['b4.jpeg'],
  },
  {
    slug: 'huehuetenango-pacamara-250g', name: 'Huehuetenango · Pacamara', region: 'Huehuetenango',
    collection: 'Signature Collection', variety: 'Pacamara', altitude: 1850,
    process: ['Lavado', 'Washed'], roast: ['Medio', 'Medium'], grams: 250, price: null,
    notes: ['Durazno, mandarina y piña · perfil cítrico', 'Peach, mandarin and pineapple · citrus profile'],
    image: '/assets/huehuetenango-pacamara-250g.jpeg',
    images: ['/assets/huehuetenango-pacamara-250g.jpeg', '/assets/huehuetenango-pacamara-250g-alternativa.jpeg'],
    sourcePhotos: ['b1.jpeg', 'b5.jpeg'],
  },
  {
    slug: 'antigua-bourbon-rosa-1750m-250g', name: 'Antigua · Bourbon Rosa · 1750 m', region: 'Antigua',
    collection: 'Signature Collection', variety: 'Bourbon Rosa', altitude: 1750,
    process: ['Lavado', 'Washed'], roast: ['Medio', 'Medium'], grams: 250, price: null,
    notes: ['Chocolate y caramelo cremoso', 'Chocolate and creamy caramel'],
    image: '/assets/antigua-bourbon-rosa-1750m-250g.jpeg',
    images: ['/assets/antigua-bourbon-rosa-1750m-250g.jpeg', '/assets/antigua-bourbon-rosa-1750m-250g-alternativa.jpeg'],
    sourcePhotos: ['b2.jpeg', 'b6.jpeg'],
  },
  {
    slug: 'antigua-bourbon-rosa-1600m-250g', name: 'Antigua · Bourbon Rosa · 1600 m', region: 'Antigua',
    collection: 'Signature Collection', variety: 'Bourbon Rosa', altitude: 1600,
    process: ['Lavado', 'Washed'], roast: ['Medio', 'Medium'], grams: 250, price: null,
    notes: ['Flores, frutos rojos, miel y cacao', 'Flowers, red fruit, honey and cacao'],
    image: '/assets/antigua-bourbon-rosa-1600m-250g.jpeg',
    images: ['/assets/antigua-bourbon-rosa-1600m-250g.jpeg'],
    sourcePhotos: ['b7.jpeg'],
  },
];

export function coffeeBySlug(slug) {return coffees.find(coffee=>coffee.slug===slug);}
export function coffeeInquiry(coffee) {return `coffee-${coffee.slug}`;}
export function coffeeName(coffee, language) {return language==='en'?(coffee.nameEn||coffee.name):coffee.name;}
