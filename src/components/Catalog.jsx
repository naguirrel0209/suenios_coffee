import React, {useState} from 'react';
import {Link} from 'react-router-dom';
import {useI18n} from '../context/i18n.jsx';
import {coffees, coffeeInquiry, coffeeName} from '../data/catalog.js';

function CoffeePhoto({coffee, src=coffee.image, priority=false}) {
  const {t,language}=useI18n();
  return <img src={src} width="1024" height="1536" loading={priority?'eager':'lazy'} decoding="async" alt={t(`Empaque de ${coffeeName(coffee,language)}, ${coffee.grams} g`,`${coffeeName(coffee,language)} packaging, ${coffee.grams} g`)}/>;
}

export function CatalogGrid({region}) {
  const {t,language}=useI18n();
  const selection=region?coffees.filter(coffee=>coffee.region===region):coffees;
  return <section className="section coffee-catalog" aria-labelledby="catalog-title">
    <div className="section-heading"><div><span className="eyebrow">{t('EL CATÁLOGO SUEÑOS','THE SUEÑOS CATALOG')}</span><h2 id="catalog-title">{region?t(<>Las expresiones de <em>{region}.</em></>,<>Expressions of <em>{region}.</em></>):t(<>Encuentra tu próximo <em>café.</em></>,<>Find your next <em>coffee.</em></>)}</h2></div><p>{t('Explora cada origen, su proceso y las notas que aparecen en su empaque.','Explore each origin, its process and the notes on its packaging.')}</p></div>
    <p className="catalog-note">{t('Información según el empaque. Consulta disponibilidad y precio de cada selección.','Information from the packaging. Ask about availability and pricing for each selection.')}</p>
    <div className="product-grid catalog-grid">{selection.map(coffee=><article className="product-card" key={coffee.slug}>
      <Link className="product-image catalog-image" to={`/products/${coffee.slug}`}><CoffeePhoto coffee={coffee}/><span className="image-tag">{coffee.grams} g</span></Link>
      <div className="product-info"><span className="eyebrow">{coffee.region} · {t(...coffee.process)}</span><Link to={`/products/${coffee.slug}`}><h3>{coffeeName(coffee,language)}</h3></Link><p>{coffee.notes?t(...coffee.notes):t('Bourbon, Catuai y Caturra · Tueste medio','Bourbon, Catuai and Caturra · Medium roast')}</p><div><span>{coffee.price!==null?`$${coffee.price.toFixed(2)} USD`:t('Precio por consulta','Price on inquiry')}</span><Link to={`/products/${coffee.slug}`} aria-label={t(`Ver ficha de ${coffeeName(coffee,language)}`,`View ${coffeeName(coffee,language)} details`)}>{t('Ver ficha','View details')}</Link></div></div>
    </article>)}</div>
  </section>;
}

export function CatalogProduct({coffee, children}) {
  const {t,language}=useI18n();
  const [imageIndex,setImageIndex]=useState(0);
  const facts=[
    [t('ORIGEN','ORIGIN'), `${coffee.region}, Guatemala`],
    [t('PRESENTACIÓN','FORMAT'), `${coffee.grams} g`],
    [t('VARIEDAD','VARIETY'), coffee.variety],
    [t('ALTITUD','ALTITUDE'), `${coffee.altitude} m`],
    [t('PROCESO','PROCESS'), t(...coffee.process)],
    [t('TUESTE','ROAST'), t(...coffee.roast)],
  ];
  return <section className="section product-detail catalog-detail">
    <div className="breadcrumbs"><Link to="/">{t('Inicio','Home')}</Link> / <Link to="/shop">{t('Café','Shop')}</Link> / {coffeeName(coffee,language)}</div>
    <div className="detail-grid"><div><div className="detail-image catalog-detail-image"><CoffeePhoto coffee={coffee} src={coffee.images[imageIndex]} priority/></div>
      {coffee.images.length>1&&<div className="thumbs catalog-thumbs" role="group" aria-label={t('Fotos del empaque','Packaging photos')}>{coffee.images.map((src,index)=><button key={src} type="button" className={imageIndex===index?'selected':''} onClick={()=>setImageIndex(index)} aria-pressed={imageIndex===index} aria-label={t(`Ver foto ${index+1} de ${coffeeName(coffee,language)}`,`Show photo ${index+1} of ${coffeeName(coffee,language)}`)}><img src={src} alt="" loading="lazy"/></button>)}</div>}
    </div><div className="detail-copy"><span className="eyebrow">{coffee.collection} · Guatemala</span><h1>{coffeeName(coffee,language)}</h1>
      {coffee.notes&&<p className="catalog-tasting">{t(...coffee.notes)}</p>}
      <dl className="catalog-facts">{facts.map(([label,value])=><div key={label}><dt>{label}</dt><dd>{value}</dd></div>)}</dl>
      <p className="catalog-note">{t('Ficha según la información del empaque. Confirma el lote y la disponibilidad antes de pedir.','Details from the packaging. Confirm the lot and availability before ordering.')}</p>
      {children||<div className="catalog-inquiry"><p className="price">{t('Precio por consulta','Price on inquiry')}</p><Link className="button dark wide" to={`/contact?interest=${coffeeInquiry(coffee)}`}>{t('CONSULTAR ESTE CAFÉ','ASK ABOUT THIS COFFEE')}</Link><p>{t('Cuéntanos cuántos frascos te interesan para confirmar precio, disponibilidad y entrega.','Tell us how many canisters you would like to confirm price, availability and delivery.')}</p></div>}
      <Link className="text-link catalog-back" to="/shop">{t('VOLVER AL CATÁLOGO','BACK TO THE CATALOG')}</Link>
    </div></div>
  </section>;
}
