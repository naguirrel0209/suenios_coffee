import React, {createContext, useContext, useEffect, useRef, useState} from 'react';
import {createRoot} from 'react-dom/client';
import {BrowserRouter, Routes, Route, Link, NavLink, Navigate, useLocation, useParams} from 'react-router-dom';
import {LanguageProvider, useI18n} from './context/i18n.jsx';
import {product, services, SQUARE_URL, INSTAGRAM_URL, CART_KEY, quantityOf, restoreCart, orderMessage, whatsappUrl, legacySlugs} from './data/commerce.js';
import CoffeeJourney from './components/CoffeeJourney.jsx';
import BrewGuide from './pages/BrewGuide.jsx';
import {CatalogGrid, CatalogProduct} from './components/Catalog.jsx';
import {coffees, coffeeBySlug, coffeeInquiry, coffeeName} from './data/catalog.js';
import './styles/style.css';
import './styles/storefront.css';
import './styles/catalog.css';
import './styles/palette.css';
import './styles/typography.css';
import './styles/brand.css';

const CartContext = createContext(null);
const navigation = [
  ['Inicio','Home','/'],['Café','Shop','/shop'],['Acatenango','Acatenango','/collections/acatenango'],
  ['Nuestra historia','Our story','/our-story'],['Orígenes','Origins','/origins'],
  ['Preparación','Brew guide','/brew-guide'],['Hospitality','Hospitality','/hospitality'],['Contacto','Contact','/contact'],
];
const preferences = [
  ['v60','V60 / Filtrado','V60 / Pour-over'],['espresso','Espresso','Espresso'],
  ['french','Prensa francesa','French press'],['drip','Cafetera de goteo','Drip coffee'],['help','Ayúdame a elegir','Help me choose'],
];

function Image({src,alt='',className='',priority=false}) {
  return <img src={src} alt={alt} className={className} loading={priority?'eager':'lazy'} decoding="async" onError={event=>{
    if(!event.currentTarget.dataset.fallback){event.currentTarget.dataset.fallback='true';event.currentTarget.src='/assets/canister-250.jpg';}
  }}/>;
}
function Logo({footer=false}) {
  const {t}=useI18n();
  return <Link className={footer?'footer-brand brand-mark':'brand brand-mark'} to="/" aria-label={t('Sueños Coffee, inicio','Sueños Coffee home')}><picture>{!footer&&<source media="(max-width: 700px)" srcSet="/assets/suenos-emblema-oficial.png"/>}<img src="/assets/suenos-logo-oficial.png" width="1117" height="810" alt="Sueños Coffee"/></picture><span className="brand-endorsement"><img src="/assets/by-deautor-firma-oficial.png" width="802" height="294" alt="by Deautor"/></span></Link>;
}
function External({href,children,className=''}) {return <a className={className} href={href} target="_blank" rel="noopener noreferrer">{children}</a>;}
function PageTitle({es,en}) {
  const {t}=useI18n();
  useEffect(()=>{document.title=`${t(es,en)} | Sueños Coffee`;},[t,es,en]);
  return null;
}
function Intro({eyebrow,title,children}) {return <div className="intro"><span className="eyebrow">{eyebrow}</span><h1>{title}</h1><p>{children}</p></div>;}

function App() {
  const {t,language,setLanguage}=useI18n();
  const location=useLocation();
  const [cart,setCart]=useState(()=>{try{return restoreCart(localStorage.getItem(CART_KEY));}catch{return restoreCart(null);}});
  const [open,setOpen]=useState(false),[menu,setMenu]=useState(false);
  const drawerRef=useRef(null),cartTrigger=useRef(null),wasOpen=useRef(false);
  useEffect(()=>{try{localStorage.setItem(CART_KEY,JSON.stringify(cart));}catch{/* Cart remains usable without storage. */}},[cart]);
  useEffect(()=>{setMenu(false);setOpen(false);window.scrollTo(0,0);},[location.pathname]);
  useEffect(()=>{
    const onKey=event=>{if(event.key==='Escape'){setOpen(false);setMenu(false);}};
    window.addEventListener('keydown',onKey);return()=>window.removeEventListener('keydown',onKey);
  },[]);
  useEffect(()=>{
    if(open) drawerRef.current?.querySelector('button')?.focus();
    else if(wasOpen.current) cartTrigger.current?.focus();
    wasOpen.current=open;
  },[open]);
  useEffect(()=>{
    if(!open)return;
    const previous=document.body.style.overflow;
    document.body.style.overflow='hidden';
    const content=[document.querySelector('main'),document.querySelector('header'),document.querySelector('footer'),document.querySelector('.announcement'),document.querySelector('.mobile-nav')].filter(Boolean);
    const prior=content.map(node=>node.inert);content.forEach(node=>{node.inert=true;});
    return()=>{document.body.style.overflow=previous;content.forEach((node,i)=>{node.inert=prior[i];});};
  },[open]);
  const add=(quantity,preference)=>{setCart(current=>({version:2,quantity:quantityOf(current.quantity+quantityOf(quantity)),preference}));setOpen(true);};
  const preference=preferences.find(p=>p[0]===cart.preference)||preferences[0];
  const menuItems=navigation.map(([es,en,path])=><NavLink key={path} end={path==='/'} to={path}>{t(es,en)}</NavLink>);
  return <CartContext.Provider value={{add}}>
    <a className="skip-link" href="#main-content">{t('Ir al contenido','Skip to content')}</a>
    <div className="announcement">{t('GUATEMALA EN EL ORIGEN. INTENCIÓN EN CADA TAZA.','GUATEMALAN ROOTS. INTENTION IN EVERY CUP.')} <span> · </span> GUATEMALA → DALLAS</div>
    <header><Logo/><nav className="desktop-nav" aria-label={t('Navegación principal','Main navigation')}>{menuItems}</nav><div className="header-actions"><button className="language-button" type="button" onClick={()=>setLanguage(language==='es'?'en':'es')} aria-label={t('Cambiar a inglés','Switch to Spanish')} lang={language==='es'?'en':'es'}>{language==='es'?'EN':'ES'}</button><button type="button" ref={cartTrigger} className="cart-button" aria-label={t(`Abrir carrito, ${cart.quantity} productos`,`Open cart, ${cart.quantity} items`)} onClick={()=>setOpen(true)}><svg width="21" height="23" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.4" aria-hidden="true"><path d="M4 8h16l-1 13H5L4 8Z"/><path d="M8 9V6a4 4 0 0 1 8 0v3"/></svg><span className="cart-count">{cart.quantity}</span></button><button type="button" className="menu-button" aria-label={menu?t('Cerrar menú','Close menu'):t('Abrir menú','Open menu')} aria-expanded={menu} aria-controls="mobile-menu" onClick={()=>setMenu(!menu)}>{menu?'×':'☰'}</button></div>{menu&&<nav id="mobile-menu" className="mobile-nav" aria-label={t('Navegación móvil','Mobile navigation')}>{menuItems}</nav>}</header>
    <main id="main-content" tabIndex="-1"><Routes>
      <Route path="/" element={<Home/>}/><Route path="/shop" element={<Shop/>}/>
      <Route path="/collections/acatenango" element={<Collection/>}/><Route path="/products/:slug" element={<Product/>}/>
      <Route path="/our-story" element={<Story/>}/><Route path="/origins" element={<Origins/>}/>
      <Route path="/brew-guide" element={<><PageTitle es="Preparación" en="Brew guide"/><BrewGuide/></>}/>
      <Route path="/hospitality" element={<Hospitality/>}/><Route path="/contact" element={<Contact/>}/>
      <Route path="*" element={<NotFound/>}/>
    </Routes></main><Footer/>
    {open&&<div className="overlay" onMouseDown={()=>setOpen(false)}><aside className="drawer" ref={drawerRef} role="dialog" aria-modal="true" aria-labelledby="cart-title" onMouseDown={event=>event.stopPropagation()} onKeyDown={event=>{
      if(event.key!=='Tab')return;const nodes=[...drawerRef.current.querySelectorAll('a[href],button:not([disabled]),input')];const first=nodes[0],last=nodes[nodes.length-1];
      if(event.shiftKey&&document.activeElement===first){event.preventDefault();last.focus();}else if(!event.shiftKey&&document.activeElement===last){event.preventDefault();first.focus();}
    }}><div className="drawer-head"><div><span className="eyebrow">{t('TU SELECCIÓN','YOUR SELECTION')}</span><h2 id="cart-title">{t('Tu café, más cerca.','Your coffee, a little closer.')}</h2></div><button type="button" aria-label={t('Cerrar carrito','Close cart')} onClick={()=>setOpen(false)}>×</button></div>
      {!cart.quantity?<div className="empty"><p>{t('Tu próximo ritual te espera.','Your next ritual is waiting.')}</p><Link className="button dark" to="/shop" onClick={()=>setOpen(false)}>{t('EXPLORAR EL CAFÉ','EXPLORE OUR COFFEE')}</Link></div>:<>
        <div className="cart-list"><div className="cart-row"><Image src={product.image} alt="Sueños Coffee · 250 g"/><div><Link to={`/products/${product.slug}`} onClick={()=>setOpen(false)}>{product.name}</Link><p>250 g · {t('Café en grano','Whole bean coffee')}</p><p>{t(preference[1],preference[2])}</p><strong>$25.00 USD</strong><div className="qty small"><button type="button" aria-label={t('Disminuir cantidad','Decrease quantity')} onClick={()=>setCart({...cart,quantity:quantityOf(cart.quantity-1,true)})}>−</button><span>{cart.quantity}</span><button type="button" disabled={cart.quantity>=99} aria-label={t('Aumentar cantidad','Increase quantity')} onClick={()=>setCart({...cart,quantity:quantityOf(cart.quantity+1)})}>+</button></div><button type="button" className="remove" onClick={()=>setCart({...cart,quantity:0})}>{t('Eliminar','Remove')}</button></div></div></div>
        <div className="cart-bottom"><div><span>{t('Subtotal de productos','Product subtotal')}</span><strong>${(cart.quantity*product.price).toFixed(2)} USD</strong></div><p>{t('Disponibilidad, envío e impuestos se confirman antes del pago.','Availability, shipping and tax are confirmed before payment.')}</p>
          <External className="button dark wide" href={SQUARE_URL}>{t('PAGAR CON SQUARE','PAY WITH SQUARE')} ↗</External>
          <p className="checkout-note">{t(`Seleccionaste ${cart.quantity} frasco(s). En Square debes elegir nuevamente esa cantidad y confirmar el total. El carrito no se transfiere automáticamente.`,`You selected ${cart.quantity} canister(s). Choose that quantity again in Square and confirm the total. The cart does not transfer automatically.`)}</p>
          <External className="button outline-dark wide" href={whatsappUrl(orderMessage(cart.quantity,t(preference[1],preference[2]),language))}>{t('CONSULTAR PEDIDO POR WHATSAPP','ASK ABOUT YOUR ORDER ON WHATSAPP')} ↗</External>
        </div>
      </>}
    </aside></div>}
  </CartContext.Provider>;
}

function Purchase({compact=false}) {
  const {t}=useI18n(),{add}=useContext(CartContext);
  const [quantity,setQuantity]=useState('1'),[preference,setPreference]=useState('v60');
  const id=React.useId();
  const valid=quantity!==''&&Number.isInteger(Number(quantity))&&Number(quantity)>=1&&Number(quantity)<=99;
  return <form className={`purchase ${compact?'purchase-compact':''}`} onSubmit={event=>{event.preventDefault();if(valid)add(Number(quantity),preference);}}>
    <p className="price">${product.price.toFixed(2)} <small>USD / {product.grams} g</small></p>
    <div className="purchase-fields"><label htmlFor={`${id}-method`}>{t('Tu preparación','Your brew method')}<select id={`${id}-method`} value={preference} onChange={event=>setPreference(event.target.value)}>{preferences.map(([key,es,en])=><option key={key} value={key}>{t(es,en)}</option>)}</select></label><label htmlFor={`${id}-qty`}>{t('Frascos','Canisters')}<input id={`${id}-qty`} type="number" inputMode="numeric" min="1" max="99" step="1" required value={quantity} onChange={event=>setQuantity(event.target.value)}/></label></div>
    <button className="button dark wide" type="submit" disabled={!valid}>{t('AGREGAR AL CARRITO','ADD TO CART')} — ${valid?(Number(quantity)*product.price).toFixed(2):'—'}</button>
    <p className="purchase-note">{t('Café en grano. Tu método nos ayuda a orientarte; no cambia la presentación. Sujeto a disponibilidad.','Whole bean coffee. Your method helps us guide you; it does not change the product. Subject to availability.')}</p>
  </form>;
}
function CoffeeFeature() {
  const {t}=useI18n();
  return <section className="section featured coffee-feature"><div className="feature-pack"><Image src={product.image} alt={t('Frasco Sueños Coffee de 250 g, negro y oro rosa','Black and rose gold 250 g Sueños Coffee canister')}/></div><div><span className="eyebrow">{t('LA SELECCIÓN SUEÑOS · ACATENANGO','THE SUEÑOS SELECTION · ACATENANGO')}</span><h2>{t(<>Un origen. Tu manera de <em>disfrutarlo.</em></>,<>One origin. Your own way to <em>enjoy it.</em></>)}</h2><p>{t("Conoce Acatenango a través de su origen, su proceso y sus notas de cata. Un café para disfrutar a tu manera, una taza a la vez.","Get to know Acatenango through its origin, process and tasting notes. Coffee to enjoy your way, one cup at a time.")}</p><Purchase compact/><Link className="text-link" to={`/products/${product.slug}`}>{t('CONOCE TU CAFÉ','KNOW YOUR COFFEE')} ↗</Link></div></section>;
}
function Home() {
  const {t}=useI18n();
  return <><PageTitle es="De los volcanes de Guatemala al corazón de Dallas" en="From Guatemala’s volcanoes to the heart of Dallas"/>
    <section className="hero"><div className="hero-copy"><span className="eyebrow light">SUEÑOS COFFEE · GUATEMALA → DALLAS</span><h1>{t(<>De los volcanes de Guatemala <em>al corazón de Dallas.</em></>,<>From Guatemala’s volcanoes <em>to the heart of Dallas.</em></>)}</h1><p>{t("Café de especialidad de Guatemala, compartido con intención en Dallas. Porque cada taza es una obra de arte.","Specialty coffee from Guatemala, shared with intention in Dallas. Because every cup is a work of art.")}</p><div className="button-row"><Link className="button ivory" to="/shop">{t('COMPRAR CAFÉ','SHOP COFFEE')} ↗</Link><Link className="button outline-light" to="/hospitality">{t('PARA TU NEGOCIO','FOR HOSPITALITY')} ↗</Link></div><div className="hero-foot"><span>GUATEMALA → DALLAS</span><span>{t('EL ARTE DE LO COTIDIANO','THE ART OF THE EVERYDAY')}</span></div></div><div className="hero-image"><Image src={product.image} priority alt={t('Sueños Coffee, frasco negro y oro rosa de 250 g','Sueños Coffee black and rose gold 250 g canister')}/><span className="vertical">{t('UN RITUAL QUE VALE LA PENA','A RITUAL WORTH KEEPING')}</span></div></section>
    <CoffeeJourney/>
    <section id="coffee-collections" className="section collections"><div className="section-heading"><div><span className="eyebrow">{t('ORIGEN, OFICIO Y CONEXIÓN','ORIGIN, CRAFT AND CONNECTION')}</span><h2>{t(<>El mundo de <em>Sueños.</em></>,<>The world of <em>Sueños.</em></>)}</h2></div><p>{t('Un café, muchas maneras de compartirlo.','One coffee, many ways to share it.')}</p></div><div className="collection-grid"><Link className="collection-tile feature" to="/collections/acatenango"><span>01 / {t('ORIGEN INSIGNIA','SIGNATURE ORIGIN')}</span><div><h3>Acatenango<br/><em>Guatemala</em></h3><p>{t('Descubre nuestras raíces.','Discover our roots.')}</p><b>{t('EXPLORAR EL ORIGEN','EXPLORE THE ORIGIN')} ↗</b></div></Link><Link className="collection-tile cream" to="/brew-guide"><span>02 / {t('TU RITUAL','YOUR RITUAL')}</span><div><h3>{t('El arte de','The art of')}<br/><em>{t('preparar.','brewing.')}</em></h3><p>{t('Un método que haces tuyo.','A method to make your own.')}</p><b>{t('ENCUENTRA TU MÉTODO','FIND YOUR METHOD')} ↗</b></div></Link><Link className="collection-tile earth" to="/hospitality"><span>03 / HOSPITALITY</span><div><h3>{t('El café','Coffee brings us')}<br/><em>{t('nos acerca.','closer.')}</em></h3><p>{t('Experiencias y asesoría para compartir.','Experiences and consulting to share.')}</p><b>{t('CONOCE LOS SERVICIOS','EXPLORE OUR SERVICES')} ↗</b></div></Link></div></section>
    <CoffeeFeature/>
    <CatalogGrid/>
    <section className="editorial dark-section"><div className="editorial-img"><Image src="/assets/acatenango.jpg" alt={t('Cafetales y paisaje de Acatenango, Guatemala','Coffee fields and landscape of Acatenango, Guatemala')}/></div><div className="editorial-copy"><span className="eyebrow light">{t('GUATEMALA · NUESTRAS RAÍCES','GUATEMALA · OUR ROOTS')}</span><h2>{t(<>Un origen por descubrir. Un ritual que haces <em>tuyo.</em></>,<>An origin to discover. A ritual to make your <em>own.</em></>)}</h2><p>{t("Acatenango, Huehuetenango y Antigua nos conectan con Guatemala. Compartimos sus cafés con el cuidado, la intención y la hospitalidad que dan vida a Sueños.","Acatenango, Huehuetenango and Antigua connect us to Guatemala. We share their coffees with the care, intention and hospitality that bring Sueños to life.")}</p><Link className="button outline-light" to="/origins">{t('DESCUBRE NUESTRO ORIGEN','DISCOVER OUR ORIGIN')} ↗</Link></div></section>
    <Experiences/>
    <section className="closing"><span className="eyebrow">{t('UNA MESA, UNA CONVERSACIÓN','A TABLE, A CONVERSATION')}</span><h2>{t(<>El buen café se <em>comparte.</em></>,<>Good coffee is meant to be <em>shared.</em></>)}</h2><p>{t('Conoce Sueños y conversemos sobre tu próxima taza en Dallas.','Meet Sueños and let’s talk about your next cup in Dallas.')}</p><External className="button dark" href={INSTAGRAM_URL}>@suenoscoffeeshop ↗</External></section>
  </>;
}
function Shop() {
  const {t}=useI18n();
  return <><PageTitle es="Nuestro café" en="Our coffee"/><Intro eyebrow={t('LA SELECCIÓN SUEÑOS','THE SUEÑOS SELECTION')} title={t(<>Un origen para cada <em>ritual.</em></>,<>An origin for every <em>ritual.</em></>)}>{t("Explora nuestros cafés de Guatemala y encuentra el perfil que acompaña tu ritual. Conoce el origen, el proceso y las notas de cata de cada selección.","Explore our Guatemalan coffees and find the profile that complements your ritual. Discover each selection's origin, process and tasting notes.")}</Intro><CatalogGrid/></>;
}
function Product() {
  const {slug}=useParams(),{t}=useI18n();
  if(legacySlugs.includes(slug))return <Navigate replace to={`/products/${product.slug}`}/>;
  const coffee=coffeeBySlug(slug);
  if(!coffee)return <NotFound/>;
  return <><PageTitle es={`${coffee.name} · ${coffee.grams} g`} en={`${coffeeName(coffee,'en')} · ${coffee.grams} g`}/><CatalogProduct key={coffee.slug} coffee={coffee}>{coffee.slug===product.slug?<Purchase/>:null}</CatalogProduct><section className="closing"><h2>{t(<>Hazlo tu <em>ritual.</em></>,<>Make it your <em>ritual.</em></>)}</h2><Link className="button dark" to="/brew-guide">{t('EXPLORA LA PREPARACIÓN','EXPLORE THE BREW GUIDE')} ↗</Link></section></>;
}
function OriginHero({collection=false}) {
  const {t}=useI18n();
  return <section className="collection-hero"><Image priority src="/assets/acatenango.jpg" alt={t('Paisaje regional de Acatenango, Guatemala','Regional landscape of Acatenango, Guatemala')}/><div><span className="eyebrow light">{t('GUATEMALA · ORIGEN INSIGNIA','GUATEMALA · SIGNATURE ORIGIN')}</span><h1>{collection?<>Acatenango, <em>Guatemala.</em></>:t(<>Cada origen tiene una <em>historia.</em></>,<>Every origin has a <em>story.</em></>)}</h1><p>{collection?t('Un lugar, una tradición y las manos que dan vida a cada taza.','A place, a tradition and the hands that bring each cup to life.'):t("Nuestra selección conecta tres regiones de Guatemala: Acatenango, Huehuetenango y Antigua. Cada una ofrece una forma distinta de descubrir el café de nuestro país.","Our selection brings together three regions of Guatemala: Acatenango, Huehuetenango and Antigua. Each offers a different way to discover our country's coffee.")}</p><Link className="button ivory" to="/shop">{t('EXPLORA EL CAFÉ','EXPLORE OUR COFFEE')} ↗</Link></div></section>;
}
function Origins() {
  const {t}=useI18n();
  return <><PageTitle es="Nuestros orígenes" en="Our origins"/><OriginHero/><section className="section split-text"><div><span className="eyebrow">{t('NUESTRO ORIGEN INSIGNIA','OUR SIGNATURE ORIGIN')}</span><h2>{t(<>El paisaje de <em>Acatenango.</em></>,<>The landscape of <em>Acatenango.</em></>)}</h2></div><div><p>{t("Acatenango forma parte del corazón de Sueños: un paisaje volcánico, una tradición cafetalera y el trabajo de productores guatemaltecos. Conoce las características de cada selección en su ficha.","Acatenango holds a place at the heart of Sueños: a volcanic landscape, a coffee-growing tradition and the work of Guatemalan producers. Explore the characteristics of each selection in its product details.")}</p><p>{t('Celebramos a las personas y los lugares detrás del café. Consulta la ficha de tu lote para conocer su historia particular.','We celebrate the people and places behind coffee. Ask for your lot sheet to discover its particular story.')}</p><External href="https://www.cafcom.com.gt/index.php/regiones-del-cafe/acatenango" className="photo-credit">{t('Fotografía regional: CAFCom','Regional photograph: CAFCom')} ↗</External></div></section><section className="section featured"><div className="origin-grid">{[['01','Guatemala',t('Nuestra raíz.','Our root.')],['02','Acatenango',t('El corazón de nuestra historia.','The heart of our story.')],['03','Dallas, Texas',t('Nuestro punto de encuentro.','Our place to connect.')]].map(([n,title,copy])=><div key={n}><span>{n}</span><h3>{title}</h3><p>{copy}</p></div>)}</div></section></>;
}
function Collection() {
  const {t}=useI18n();
  return <><PageTitle es="Acatenango" en="Acatenango"/><OriginHero collection/><section className="section split-text"><div><span className="eyebrow">{t('UN LUGAR CON HISTORIA','A PLACE WITH A STORY')}</span><h2>{t(<>Raíces volcánicas.<br/><em>Carácter propio.</em></>,<>Volcanic roots.<br/><em>A character of its own.</em></>)}</h2></div><div><p>{t('Acatenango representa el corazón de Sueños: un paisaje volcánico, una rica tradición cafetalera y el trabajo de productores guatemaltecos.','Acatenango represents the heart of Sueños: a volcanic landscape, a rich coffee tradition and the work of Guatemalan producers.')}</p><Link className="text-link" to="/origins">{t('NUESTRO ORIGEN','OUR ORIGIN')} →</Link></div></section><CatalogGrid region="Acatenango"/></>;
}
function Story() {
  const {t}=useI18n();
  return <><PageTitle es="Nuestra historia" en="Our story"/><section className="story-hero"><div><span className="eyebrow light">{t('NUESTRA HISTORIA · SUEÑOS COFFEE','OUR STORY · SUEÑOS COFFEE')}</span><h1>{t(<>Café con <em>intención.</em></>,<>Coffee with <em>intention.</em></>)}</h1><p>{t("Sueños nace de una idea: despertar sueños en cada taza. Conectamos el café de especialidad de Guatemala con la vida cotidiana de Dallas.","Sueños begins with an idea: to awaken dreams in every cup. We connect Guatemalan specialty coffee with everyday life in Dallas.")}</p></div></section><section className="section split-text"><div><span className="eyebrow">{t('LA FILOSOFÍA SUEÑOS','THE SUEÑOS PHILOSOPHY')}</span><h2>{t(<>Vivir y compartir momentos con <em>intención.</em></>,<>Living and sharing moments with <em>intention.</em></>)}</h2></div><div><p>{t("Nuestra misión es seleccionar, tostar y compartir cafés de Huehuetenango, Acatenango y Antigua, y acompañarte a descubrir sus sabores y prepararlos con confianza.","Our mission is to select, roast and share coffees from Huehuetenango, Acatenango and Antigua, and help you discover their flavors and brew them with confidence.")}</p><p>{t("Somos una marca respaldada por Café Deautor. Compartimos una misma convicción: el café es arte. Sueños la expresa con raíces guatemaltecas, calidez latina y una invitación a compartir.","We are a brand backed by Café Deautor. We share the same belief: coffee is art. Sueños expresses it through Guatemalan roots, Latin warmth and an invitation to share.")}</p></div></section><section className="values section"><span className="eyebrow">{t('EN LO QUE CREEMOS','THE THINGS WE BELIEVE IN')}</span><h2>{t(<>Guiados por la <em>intención.</em></>,<>Guided by <em>intention.</em></>)}</h2><div className="value-grid">{[[t("Origen honesto","Honest origins"),t("Celebramos la procedencia de cada café y compartimos información clara sobre su región, proceso y perfil.","We celebrate the origins of each coffee and share clear information about its region, process and profile.")],[t("Intención y arte cotidiano","Intention and everyday art"),t("Cuidamos los detalles y creemos que preparar una taza puede transformar un momento sencillo en algo especial.","We care for the details and believe that brewing a cup can turn an ordinary moment into something special.")],[t("Hospitalidad y comunidad","Hospitality and community"),t("Compartimos lo que sabemos con calidez. Una taza es también una oportunidad para conversar, aprender y encontrarnos.","We share what we know with warmth. A cup is also an opportunity to talk, learn and connect.")]].map(([title,copy],i)=><div key={i}><span>0{i+1}</span><h3>{title}</h3><p>{copy}</p></div>)}</div></section><Experiences/></>;
}
function Experiences() {
  const {t}=useI18n();
  return <section className="section experiences"><span className="eyebrow">{t('MÁS FORMAS DE COMPARTIR','MORE WAYS TO SHARE')}</span><h2>{t(<>El café nos <em>acerca.</em></>,<>Coffee brings us <em>closer.</em></>)}</h2><div className="experience-grid"><article><span className="eyebrow">01 / {t('JUNTOS','TOGETHER')}</span><h3>{t('Catas privadas','Private tastings')}</h3><p>{t("Un encuentro para descubrir aromas, sabores e historias del café guatemalteco. Consulta las opciones de catas privadas en Dallas.","A chance to discover the aromas, flavors and stories of Guatemalan coffee. Ask about private tasting options in Dallas.")}</p><Link className="text-link" to="/contact?interest=tasting">{t('SOLICITAR UNA CATA','ASK ABOUT A TASTING')} ↗</Link></article><article><span className="eyebrow">02 / {t('CON PROPÓSITO','WITH PURPOSE')}</span><h3>{t('Regalos con intención','Gifting, thoughtfully')}</h3><p>{t("Comparte café con origen y una historia que contar. Consulta las opciones disponibles para celebraciones, equipos y ocasiones especiales.","Share coffee with an origin and a story to tell. Ask about available options for celebrations, teams and special occasions.")}</p><Link className="text-link" to="/contact?interest=gifting">{t('CONSULTAR REGALOS','ASK ABOUT GIFTS')} ↗</Link></article></div></section>;
}
function Hospitality() {
  const {t}=useI18n();
  return <><PageTitle es="Hospitality y consultoría" en="Hospitality and consulting"/><section className="hospitality-hero section dark-section"><span className="eyebrow light">SUEÑOS COFFEE CONSULTING</span><h1>{t(<>La última impresión también se sirve en <em>taza.</em></>,<>Your last course deserves a better <em>cup.</em></>)}</h1><p>{t("Acompañamos a restaurantes y cafeterías a cuidar cada taza: desde la preparación y la consistencia hasta la experiencia de sus clientes. Conocimiento de café, compartido con cercanía.","We help restaurants and cafés care for every cup, from brewing and consistency to their guests' experience. Coffee expertise, shared with a personal touch.")}</p><Link className="button ivory" to="/contact?interest=hospitality">{t('CONVERSEMOS','START A CONVERSATION')} ↗</Link></section><section className="section"><div className="section-heading"><div><span className="eyebrow">{t('UN SERVICIO CON INTENCIÓN','SERVICE WITH INTENTION')}</span><h2>{t(<>Tu siguiente <em>capítulo.</em></>,<>Your next <em>chapter.</em></>)}</h2></div></div><div className="service-grid">{services.map((service,i)=><article key={service.name}><span className="eyebrow">0{i+1} / CONSULTING</span><h3>{service.name}</h3><p>{t(...service.description)}</p><div className="service-price">{service.price} <small>USD · {t(...service.unit)}</small></div><Link className="text-link" to={`/contact?interest=${encodeURIComponent(service.name)}`}>{t('SOLICITAR PROPUESTA','REQUEST A PROPOSAL')} ↗</Link></article>)}</div><p className="commercial-note">{t('Precios iniciales en USD. Alcance por propuesta. Café, equipo y producción externa se cotizan por separado. Suministro recurrente sujeto a volumen y disponibilidad.','Starting prices in USD. Scope by proposal. Coffee, equipment and external production are quoted separately. Recurring supply depends on volume and availability.')}</p></section><Experiences/></>;
}

function Contact() {
  const {t}=useI18n(),location=useLocation();
  const interest=new URLSearchParams(location.search).get('interest')||'coffee';
  const [name,setName]=useState(''),[email,setEmail]=useState(''),[message,setMessage]=useState(''),[prepared,setPrepared]=useState(''),[copied,setCopied]=useState(false);
  const [subject,setSubject]=useState(interest);
  useEffect(()=>{setSubject(interest);setPrepared('');setCopied(false);},[interest]);
  const subjects=[['coffee',t('Sobre el café','About our coffee')],['tasting',t('Cata privada','Private tasting')],['gifting',t('Regalos','Gifting')],['hospitality','Hospitality'],...services.map(s=>[s.name,s.name]),...coffees.map(coffee=>[coffeeInquiry(coffee),`${t(coffee.name,coffeeName(coffee,'en'))} · ${coffee.grams} g`])];
  const subjectLabel=subjects.find(s=>s[0]===subject)?.[1]||subjects[0][1];
  const questions=[
    [t('¿Cómo compro?','How do I order?'),t('El Acatenango lavado de 250 g puede añadirse al carrito para pagar con Square; elige nuevamente la cantidad y confirma el total allí. En las demás fichas, usa Consultar este café para confirmar precio y disponibilidad.','The 250 g washed Acatenango can be added to the cart for Square payment; choose the quantity again and confirm the total there. For other selections, use Ask about this coffee to confirm price and availability.')],
    [t('¿Es siempre el mismo lote?','Is it always the same lot?'),t('La selección puede cambiar según disponibilidad. Solicita la ficha del lote actual para conocer productor, proceso, tueste y notas.','The selection may change with availability. Ask for the current lot sheet to learn about the producer, process, roast and tasting notes.')],
    [t('¿El café viene en grano o molido?','Is the coffee whole bean or ground?'),t('El Acatenango lavado de 250 g se ofrece en grano. Para las demás selecciones y presentaciones, consulta disponibilidad y formato antes de pedir.','The 250 g washed Acatenango is offered whole bean. For other selections and sizes, ask about availability and format before ordering.')],
    [t('¿Cómo se confirman envío e impuestos?','How are shipping and taxes confirmed?'),t('Confirma disponibilidad, envío, impuestos y total final antes de pagar. Puedes contactarnos por WhatsApp para consultar tu pedido.','Confirm availability, shipping, taxes and the final total before paying. You can contact us on WhatsApp about your order.')],
    [t('¿Trabajan con restaurantes?','Do you work with restaurants?'),t('Sí. Sueños Coffee Consulting ofrece diagnóstico, transformación, experiencias a medida y acompañamiento. El alcance se define por propuesta.','Yes. Sueños Coffee Consulting offers audits, transformation, bespoke experiences and ongoing support. Scope is agreed by proposal.')],
    [t('¿Cómo guardo mi café?','How should I store my coffee?'),t('Mantén el frasco sellado, en un lugar fresco y seco, lejos de la luz directa.','Keep the canister sealed in a cool, dry place away from direct sunlight.')],
  ];
  return <><PageTitle es="Contacto y preguntas frecuentes" en="Contact and FAQ"/><Intro eyebrow={t('ESTAMOS PARA ACOMPAÑARTE','WE ARE HERE TO HELP')} title={t(<>Hagamos del café algo más <em>significativo.</em></>,<>Let’s make coffee mean a little <em>more.</em></>)}>{t("¿Buscas tu próximo café, una experiencia para compartir o acompañamiento para tu negocio? Cuéntanos qué tienes en mente. Estamos para orientarte.","Looking for your next coffee, an experience to share or support for your business? Tell us what you have in mind. We're here to guide you.")}</Intro><section className="section contact-grid"><div className="form-card"><span className="eyebrow">{t('COMIENZA UNA CONVERSACIÓN','START A CONVERSATION')}</span><h2>{t('Prepara tu consulta.','Prepare your inquiry.')}</h2><p>{t('Prepararemos tu mensaje para que lo revises y decidas cuándo enviarlo por WhatsApp o Instagram.','We will prepare your message so you can review it and decide when to send it via WhatsApp or Instagram.')}</p><form onSubmit={event=>{event.preventDefault();setCopied(false);setPrepared(t(`Hola Sueños Coffee, soy ${name}. Mi consulta es sobre: ${subjectLabel}.\n${message}${email?`\nMi correo: ${email}`:''}`,`Hello Sueños Coffee, my name is ${name}. I am interested in: ${subjectLabel}.\n${message}${email?`\nMy email: ${email}`:''}`));}}><div className="form-row"><label>{t('Nombre','Name')}<input required name="name" autoComplete="name" value={name} onChange={event=>setName(event.target.value)}/></label><label>{t('Correo (opcional)','Email (optional)')}<input type="email" name="email" autoComplete="email" value={email} onChange={event=>setEmail(event.target.value)}/></label></div><label>{t('Asunto','Subject')}<select value={subject} onChange={event=>setSubject(event.target.value)}>{subjects.map(([value,label])=><option value={value} key={value}>{label}</option>)}</select></label><label>{t('Tu mensaje','Your message')}<textarea required rows="5" value={message} onChange={event=>setMessage(event.target.value)}/></label><button className="button dark" type="submit">{t('PREPARAR MENSAJE','PREPARE MESSAGE')} ↗</button></form>{prepared&&<div className="prepared-inquiry"><h3>{t('Tu mensaje está listo.','Your message is ready.')}</h3><label>{t('Consulta preparada','Prepared inquiry')}<textarea rows="6" value={prepared} onChange={event=>{setPrepared(event.target.value);setCopied(false);}}/></label><div className="button-row"><External className="button dark" href={whatsappUrl(prepared)}>{t('ABRIR WHATSAPP','OPEN WHATSAPP')} ↗</External><button type="button" className="button outline-dark" onClick={async()=>{try{await navigator.clipboard.writeText(prepared);setCopied(true);}catch{setCopied(false);}}}>{copied?t('COPIADO','COPIED'):t('COPIAR MENSAJE','COPY MESSAGE')}</button></div><p>{t('Para Instagram, copia el mensaje y pégalo en una conversación con nuestra cuenta. Si no puedes copiar automáticamente, selecciona el texto.','For Instagram, copy the message and paste it into a conversation with our account. If automatic copying is unavailable, select the text.')}</p><External className="text-link" href={INSTAGRAM_URL}>{t('ABRIR INSTAGRAM','OPEN INSTAGRAM')} ↗</External></div>}</div><div className="contact-card"><span className="eyebrow light">SUEÑOS COFFEE · DALLAS, TEXAS</span><h2>{t(<>Café con intención.<br/><em>Conexiones con sentido.</em></>,<>Thoughtful coffee.<br/><em>Meaningful connections.</em></>)}</h2><p>{t('Raíces guatemaltecas, momentos compartidos.','Guatemalan roots, shared moments.')}</p><External className="text-link" href={INSTAGRAM_URL}>@suenoscoffeeshop ↗</External><div className="contact-line">GUATEMALA → DALLAS</div></div></section><section className="section faq"><div className="center"><span className="eyebrow">{t('UN POCO MÁS DE INFORMACIÓN','A LITTLE MORE INFORMATION')}</span><h2>{t(<>Preguntas <em>frecuentes.</em></>,<>Frequently asked <em>questions.</em></>)}</h2></div>{questions.map(([question,answer],i)=><details className="faq-item" key={i}><summary>{question}<span aria-hidden="true">+</span></summary><p>{answer}</p></details>)}</section></>;
}
function Footer() {
  const {t}=useI18n();
  return <footer><div className="footer-grid"><div><Logo footer/><p>{t("Sueños Coffee, by Deautor. Café de especialidad de Guatemala, hospitalidad latina y arte cotidiano, compartidos desde Dallas. Sueña despierto. Una taza a la vez.","Sueños Coffee, by Deautor. Guatemalan specialty coffee, Latin hospitality and everyday art, shared from Dallas. Dream with your eyes open. One cup at a time.")}</p><span className="eyebrow">GUATEMALA → DALLAS</span></div><div><h3>{t('DESCUBRE','DISCOVER')}</h3><Link to="/shop">{t('Nuestro café','Our coffee')}</Link><Link to="/collections/acatenango">Acatenango</Link><Link to="/origins">{t('Nuestros orígenes','Our origins')}</Link></div><div><h3>{t('EL MUNDO SUEÑOS','THE SUEÑOS WORLD')}</h3><Link to="/our-story">{t('Nuestra historia','Our story')}</Link><Link to="/brew-guide">{t('Guía de preparación','Brew guide')}</Link><Link to="/hospitality">Hospitality</Link><Link to="/contact">{t('Contacto y preguntas','Contact and FAQ')}</Link></div><div><h3>{t('UNA INVITACIÓN A COMPARTIR','AN INVITATION TO SHARE')}</h3><p>{t('Una mesa, una conversación y un origen por descubrir.','A table, a conversation and an origin to discover.')}</p><External href={INSTAGRAM_URL} className="text-link">@suenoscoffeeshop ↗</External></div></div><div className="footer-bottom"><span>© {new Date().getFullYear()} SUEÑOS COFFEE BY DEAUTOR</span><span>{t('CON INTENCIÓN, DESDE GUATEMALA','WITH INTENTION, FROM GUATEMALA')}</span></div></footer>;
}
function NotFound() {
  const {t}=useI18n();
  return <section className="section"><PageTitle es="Página no encontrada" en="Page not found"/><h1>{t('Página no encontrada','Page not found')}</h1><Link className="text-link" to="/">{t('VOLVER AL INICIO','RETURN HOME')} →</Link></section>;
}

createRoot(document.getElementById('root')).render(<BrowserRouter><LanguageProvider><App/></LanguageProvider></BrowserRouter>);
