export const methods = {
  v60: {name: ['V60 / Filtrado', 'V60 / Pour-over'], ratio: 16, dose: 20, time: ['2:30–3:00 min','2:30–3:00 min'], grind: ['Molienda media · agua a 92–96 °C','Medium grind · water at 92–96 °C'],
    steps: [
      ['Prepara el filtro', 'Prepare the filter', 'Enjuaga el filtro y precalienta el recipiente. Añade el café con molienda media.', 'Rinse the filter and warm the vessel. Add medium-ground coffee.'],
      ['Deja florecer', 'Let it bloom', 'Humedece el café de manera uniforme con una pequeña parte del agua y deja que libere sus aromas.', 'Wet the grounds evenly with a little of the water and let the aromas open up.'],
      ['Vierte con intención', 'Pour with intention', 'Añade el resto del agua poco a poco, en círculos suaves. Mantén un flujo constante.', 'Add the remaining water slowly in gentle circles. Keep the flow steady.'],
      ['Deja filtrar y disfruta', 'Let it drain and enjoy', 'Espera a que termine de gotear, retira el filtro y sirve tu café.', 'Let the coffee finish dripping, remove the filter and serve.'],
    ]},
  french: {name: ['Prensa francesa','French press'], ratio: 16, dose: 30, time: ['4:00 min','4:00 min'], grind: ['Molienda gruesa · agua a 92–96 °C','Coarse grind · water at 92–96 °C'],
    steps: [
      ['Comienza con el café', 'Start with coffee', 'Precalienta la prensa y añade el café con molienda gruesa.', 'Warm the press and add coarsely ground coffee.'],
      ['Añade agua y mezcla', 'Add water and stir', 'Vierte el agua caliente sobre el café. Remueve suavemente para humedecerlo todo.', 'Pour hot water over the grounds. Stir gently to wet them evenly.'],
      ['Dale su tiempo', 'Give it time', 'Coloca la tapa con el émbolo arriba y deja infusionar durante unos cuatro minutos.', 'Place the lid with the plunger raised and steep for about four minutes.'],
      ['Baja el émbolo y sirve', 'Press slowly and serve', 'Baja el émbolo lentamente, sin forzarlo. Sirve el café para detener la extracción.', 'Lower the plunger slowly without forcing it. Serve to stop the extraction.'],
    ]},
  espresso: {name: ['Espresso','Espresso'], ratio: 2, dose: 18, time: ['25–30 s','25–30 sec'], grind: ['Molienda fina · ajusta a tu máquina','Fine grind · adjust for your machine'],
    steps: [
      ['Dosifica', 'Dose', 'Muele fino y coloca el café en el portafiltro limpio y seco.', 'Grind finely and dose the coffee into a clean, dry portafilter.'],
      ['Distribuye y compacta', 'Distribute and tamp', 'Distribuye de manera uniforme y compacta con una superficie nivelada.', 'Distribute evenly and tamp with a level surface.'],
      ['Extrae', 'Extract', 'Coloca el portafiltro e inicia la extracción. Usa una balanza para seguir el rendimiento.', 'Lock in the portafilter and start extraction. Use a scale to track the yield.'],
      ['Prueba y ajusta', 'Taste and adjust', 'Prueba el resultado. Ajusta la molienda para buscar una taza equilibrada.', 'Taste the result. Adjust the grind to find a balanced cup.'],
    ]},
};

export function calculateRecipe(method, value) {
  if (!Object.hasOwn(methods, method)) return null;
  if (String(value).trim() === '') return null;
  const dose = Number(value);
  if (!Number.isFinite(dose) || dose < 1 || dose > 100) return null;
  return {dose, output: Math.round(dose * methods[method].ratio * 10) / 10, espresso: method === 'espresso'};
}

const clamp = n => Math.min(1, Math.max(0, n));
const ease = (p, a, b) => {const n = clamp((p-a)/(b-a)); return n*n*(3-2*n);};
export function brewFrame(method, progress) {
  const p = clamp(progress);
  const pouring = ease(p,.18,.4) * (1-ease(p,.64,.82));
  const cup = ease(p,.55,.95);
  if (method === 'french') return {
    kettle: {transform:`translate(${-34*(1-ease(p,.1,.25))}px, 0px) rotate(${22*pouring}deg)`, opacity:1-ease(p,.42,.58)},
    water: {transform:`scaleY(${ease(p,.22,.47)})`, opacity:.65},
    stream: {transform:`scaleY(${ease(p,.12,.26)*(1-ease(p,.4,.56))})`, opacity:ease(p,.12,.26)*(1-ease(p,.4,.56))},
    plunger: {transform:`translate(0px, ${118*ease(p,.57,.86)}px)`},
    grounds: {transform:`translate(0px, ${-45*Math.sin(p*Math.PI)+20*ease(p,.6,.9)}px)`, opacity:.75},
    serve: {transform:`translate(0px, ${22*(1-cup)}px)`, opacity:cup},
    steam: {opacity:ease(p,.82,1)},
  };
  if (method === 'espresso') return {
    portafilter: {transform:`translate(${-85*(1-ease(p,.28,.48))}px, ${36*(1-ease(p,.28,.48))}px) rotate(${-16*(1-ease(p,.28,.48))}deg)`},
    tamper: {transform:`translate(0px, ${45*ease(p,.08,.2)-75*ease(p,.22,.38)}px)`, opacity:1-ease(p,.28,.4)},
    stream: {transform:`scaleY(${ease(p,.48,.61)})`, opacity:ease(p,.48,.56)*(1-ease(p,.86,.95))},
    coffee: {transform:`scaleY(${.1+.9*cup})`, opacity:cup},
    steam: {opacity:ease(p,.84,1)},
  };
  return {
    kettle: {transform:`translate(${-25*(1-ease(p,0,.15))}px, ${-38*ease(p,.73,.94)}px) rotate(${24*pouring}deg)`, opacity:1-ease(p,.73,.94)},
    stream: {transform:`scaleY(${pouring})`, opacity:pouring},
    bloom: {transform:`scale(${.7+.3*ease(p,.2,.4)})`, opacity:ease(p,.2,.4)*(1-ease(p,.55,.85))},
    drip: {transform:`scaleY(${ease(p,.32,.53)})`, opacity:ease(p,.32,.45)*(1-ease(p,.8,.95))},
    coffee: {transform:`scaleY(${.1+.9*cup})`, opacity:cup},
    steam: {opacity:ease(p,.84,1)},
  };
}
