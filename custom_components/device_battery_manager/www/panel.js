var e=globalThis,t=e.ShadowRoot&&(e.ShadyCSS===void 0||e.ShadyCSS.nativeShadow)&&`adoptedStyleSheets`in Document.prototype&&`replace`in CSSStyleSheet.prototype,n=Symbol(),r=new WeakMap,i=class{constructor(e,t,r){if(this._$cssResult$=!0,r!==n)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=e,this.t=t}get styleSheet(){let e=this.o,n=this.t;if(t&&e===void 0){let t=n!==void 0&&n.length===1;t&&(e=r.get(n)),e===void 0&&((this.o=e=new CSSStyleSheet).replaceSync(this.cssText),t&&r.set(n,e))}return e}toString(){return this.cssText}},a=e=>new i(typeof e==`string`?e:e+``,void 0,n),o=(e,...t)=>new i(e.length===1?e[0]:t.reduce((t,n,r)=>t+(e=>{if(!0===e._$cssResult$)return e.cssText;if(typeof e==`number`)return e;throw Error(`Value passed to 'css' function must be a 'css' function result: `+e+`. Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.`)})(n)+e[r+1],e[0]),e,n),s=(n,r)=>{if(t)n.adoptedStyleSheets=r.map(e=>e instanceof CSSStyleSheet?e:e.styleSheet);else for(let t of r){let r=document.createElement(`style`),i=e.litNonce;i!==void 0&&r.setAttribute(`nonce`,i),r.textContent=t.cssText,n.appendChild(r)}},c=t?e=>e:e=>e instanceof CSSStyleSheet?(e=>{let t=``;for(let n of e.cssRules)t+=n.cssText;return a(t)})(e):e,{is:l,defineProperty:u,getOwnPropertyDescriptor:d,getOwnPropertyNames:ee,getOwnPropertySymbols:te,getPrototypeOf:ne}=Object,f=globalThis,p=f.trustedTypes,re=p?p.emptyScript:``,ie=f.reactiveElementPolyfillSupport,m=(e,t)=>e,h={toAttribute(e,t){switch(t){case Boolean:e=e?re:null;break;case Object:case Array:e=e==null?e:JSON.stringify(e)}return e},fromAttribute(e,t){let n=e;switch(t){case Boolean:n=e!==null;break;case Number:n=e===null?null:Number(e);break;case Object:case Array:try{n=JSON.parse(e)}catch{n=null}}return n}},g=(e,t)=>!l(e,t),_={attribute:!0,type:String,converter:h,reflect:!1,useDefault:!1,hasChanged:g};Symbol.metadata??=Symbol(`metadata`),f.litPropertyMetadata??=new WeakMap;var v=class extends HTMLElement{static addInitializer(e){this._$Ei(),(this.l??=[]).push(e)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(e,t=_){if(t.state&&(t.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(e)&&((t=Object.create(t)).wrapped=!0),this.elementProperties.set(e,t),!t.noAccessor){let n=Symbol(),r=this.getPropertyDescriptor(e,n,t);r!==void 0&&u(this.prototype,e,r)}}static getPropertyDescriptor(e,t,n){let{get:r,set:i}=d(this.prototype,e)??{get(){return this[t]},set(e){this[t]=e}};return{get:r,set(t){let a=r?.call(this);i?.call(this,t),this.requestUpdate(e,a,n)},configurable:!0,enumerable:!0}}static getPropertyOptions(e){return this.elementProperties.get(e)??_}static _$Ei(){if(this.hasOwnProperty(m(`elementProperties`)))return;let e=ne(this);e.finalize(),e.l!==void 0&&(this.l=[...e.l]),this.elementProperties=new Map(e.elementProperties)}static finalize(){if(this.hasOwnProperty(m(`finalized`)))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(m(`properties`))){let e=this.properties,t=[...ee(e),...te(e)];for(let n of t)this.createProperty(n,e[n])}let e=this[Symbol.metadata];if(e!==null){let t=litPropertyMetadata.get(e);if(t!==void 0)for(let[e,n]of t)this.elementProperties.set(e,n)}this._$Eh=new Map;for(let[e,t]of this.elementProperties){let n=this._$Eu(e,t);n!==void 0&&this._$Eh.set(n,e)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(e){let t=[];if(Array.isArray(e)){let n=new Set(e.flat(1/0).reverse());for(let e of n)t.unshift(c(e))}else e!==void 0&&t.push(c(e));return t}static _$Eu(e,t){let n=t.attribute;return!1===n?void 0:typeof n==`string`?n:typeof e==`string`?e.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(e=>this.enableUpdating=e),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(e=>e(this))}addController(e){(this._$EO??=new Set).add(e),this.renderRoot!==void 0&&this.isConnected&&e.hostConnected?.()}removeController(e){this._$EO?.delete(e)}_$E_(){let e=new Map,t=this.constructor.elementProperties;for(let n of t.keys())this.hasOwnProperty(n)&&(e.set(n,this[n]),delete this[n]);e.size>0&&(this._$Ep=e)}createRenderRoot(){let e=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return s(e,this.constructor.elementStyles),e}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(e=>e.hostConnected?.())}enableUpdating(e){}disconnectedCallback(){this._$EO?.forEach(e=>e.hostDisconnected?.())}attributeChangedCallback(e,t,n){this._$AK(e,n)}_$ET(e,t){let n=this.constructor.elementProperties.get(e),r=this.constructor._$Eu(e,n);if(r!==void 0&&!0===n.reflect){let i=(n.converter?.toAttribute===void 0?h:n.converter).toAttribute(t,n.type);this._$Em=e,i==null?this.removeAttribute(r):this.setAttribute(r,i),this._$Em=null}}_$AK(e,t){let n=this.constructor,r=n._$Eh.get(e);if(r!==void 0&&this._$Em!==r){let e=n.getPropertyOptions(r),i=typeof e.converter==`function`?{fromAttribute:e.converter}:e.converter?.fromAttribute===void 0?h:e.converter;this._$Em=r;let a=i.fromAttribute(t,e.type);this[r]=a??this._$Ej?.get(r)??a,this._$Em=null}}requestUpdate(e,t,n,r=!1,i){if(e!==void 0){let a=this.constructor;if(!1===r&&(i=this[e]),n??=a.getPropertyOptions(e),!((n.hasChanged??g)(i,t)||n.useDefault&&n.reflect&&i===this._$Ej?.get(e)&&!this.hasAttribute(a._$Eu(e,n))))return;this.C(e,t,n)}!1===this.isUpdatePending&&(this._$ES=this._$EP())}C(e,t,{useDefault:n,reflect:r,wrapped:i},a){n&&!(this._$Ej??=new Map).has(e)&&(this._$Ej.set(e,a??t??this[e]),!0!==i||a!==void 0)||(this._$AL.has(e)||(this.hasUpdated||n||(t=void 0),this._$AL.set(e,t)),!0===r&&this._$Em!==e&&(this._$Eq??=new Set).add(e))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(e){Promise.reject(e)}let e=this.scheduleUpdate();return e!=null&&await e,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[e,t]of this._$Ep)this[e]=t;this._$Ep=void 0}let e=this.constructor.elementProperties;if(e.size>0)for(let[t,n]of e){let{wrapped:e}=n,r=this[t];!0!==e||this._$AL.has(t)||r===void 0||this.C(t,void 0,n,r)}}let e=!1,t=this._$AL;try{e=this.shouldUpdate(t),e?(this.willUpdate(t),this._$EO?.forEach(e=>e.hostUpdate?.()),this.update(t)):this._$EM()}catch(t){throw e=!1,this._$EM(),t}e&&this._$AE(t)}willUpdate(e){}_$AE(e){this._$EO?.forEach(e=>e.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(e)),this.updated(e)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(e){return!0}update(e){this._$Eq&&=this._$Eq.forEach(e=>this._$ET(e,this[e])),this._$EM()}updated(e){}firstUpdated(e){}};v.elementStyles=[],v.shadowRootOptions={mode:`open`},v[m(`elementProperties`)]=new Map,v[m(`finalized`)]=new Map,ie?.({ReactiveElement:v}),(f.reactiveElementVersions??=[]).push(`2.1.2`);var y=globalThis,b=e=>e,x=y.trustedTypes,S=x?x.createPolicy(`lit-html`,{createHTML:e=>e}):void 0,C=`$lit$`,w=`lit$${Math.random().toFixed(9).slice(2)}$`,ae=`?`+w,oe=`<${ae}>`,T=document,E=()=>T.createComment(``),D=e=>e===null||typeof e!=`object`&&typeof e!=`function`,O=Array.isArray,se=e=>O(e)||typeof e?.[Symbol.iterator]==`function`,k=`[ 	
\f\r]`,A=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,j=/-->/g,ce=/>/g,M=RegExp(`>|${k}(?:([^\\s"'>=/]+)(${k}*=${k}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`,`g`),N=/'/g,P=/"/g,F=/^(?:script|style|textarea|title)$/i,I=(e=>(t,...n)=>({_$litType$:e,strings:t,values:n}))(1),L=Symbol.for(`lit-noChange`),R=Symbol.for(`lit-nothing`),z=new WeakMap,B=T.createTreeWalker(T,129);function V(e,t){if(!O(e)||!e.hasOwnProperty(`raw`))throw Error(`invalid template strings array`);return S===void 0?t:S.createHTML(t)}var le=(e,t)=>{let n=e.length-1,r=[],i,a=t===2?`<svg>`:t===3?`<math>`:``,o=A;for(let t=0;t<n;t++){let n=e[t],s,c,l=-1,u=0;for(;u<n.length&&(o.lastIndex=u,c=o.exec(n),c!==null);)u=o.lastIndex,o===A?c[1]===`!--`?o=j:c[1]===void 0?c[2]===void 0?c[3]!==void 0&&(o=M):(F.test(c[2])&&(i=RegExp(`</`+c[2],`g`)),o=M):o=ce:o===M?c[0]===`>`?(o=i??A,l=-1):c[1]===void 0?l=-2:(l=o.lastIndex-c[2].length,s=c[1],o=c[3]===void 0?M:c[3]===`"`?P:N):o===P||o===N?o=M:o===j||o===ce?o=A:(o=M,i=void 0);let d=o===M&&e[t+1].startsWith(`/>`)?` `:``;a+=o===A?n+oe:l>=0?(r.push(s),n.slice(0,l)+C+n.slice(l)+w+d):n+w+(l===-2?t:d)}return[V(e,a+(e[n]||`<?>`)+(t===2?`</svg>`:t===3?`</math>`:``)),r]},H=class e{constructor({strings:t,_$litType$:n},r){let i;this.parts=[];let a=0,o=0,s=t.length-1,c=this.parts,[l,u]=le(t,n);if(this.el=e.createElement(l,r),B.currentNode=this.el.content,n===2||n===3){let e=this.el.content.firstChild;e.replaceWith(...e.childNodes)}for(;(i=B.nextNode())!==null&&c.length<s;){if(i.nodeType===1){if(i.hasAttributes())for(let e of i.getAttributeNames())if(e.endsWith(C)){let t=u[o++],n=i.getAttribute(e).split(w),r=/([.?@])?(.*)/.exec(t);c.push({type:1,index:a,name:r[2],strings:n,ctor:r[1]===`.`?de:r[1]===`?`?fe:r[1]===`@`?pe:G}),i.removeAttribute(e)}else e.startsWith(w)&&(c.push({type:6,index:a}),i.removeAttribute(e));if(F.test(i.tagName)){let e=i.textContent.split(w),t=e.length-1;if(t>0){i.textContent=x?x.emptyScript:``;for(let n=0;n<t;n++)i.append(e[n],E()),B.nextNode(),c.push({type:2,index:++a});i.append(e[t],E())}}}else if(i.nodeType===8){if(i.data===ae)c.push({type:2,index:a});else{let e=-1;for(;(e=i.data.indexOf(w,e+1))!==-1;)c.push({type:7,index:a}),e+=w.length-1}}a++}}static createElement(e,t){let n=T.createElement(`template`);return n.innerHTML=e,n}};function U(e,t,n=e,r){if(t===L)return t;let i=r===void 0?n._$Cl:n._$Co?.[r],a=D(t)?void 0:t._$litDirective$;return i?.constructor!==a&&(i?._$AO?.(!1),a===void 0?i=void 0:(i=new a(e),i._$AT(e,n,r)),r===void 0?n._$Cl=i:(n._$Co??=[])[r]=i),i!==void 0&&(t=U(e,i._$AS(e,t.values),i,r)),t}var ue=class{constructor(e,t){this._$AV=[],this._$AN=void 0,this._$AD=e,this._$AM=t}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(e){let{el:{content:t},parts:n}=this._$AD,r=(e?.creationScope??T).importNode(t,!0);B.currentNode=r;let i=B.nextNode(),a=0,o=0,s=n[0];for(;s!==void 0;){if(a===s.index){let t;s.type===2?t=new W(i,i.nextSibling,this,e):s.type===1?t=new s.ctor(i,s.name,s.strings,this,e):s.type===6&&(t=new me(i,this,e)),this._$AV.push(t),s=n[++o]}a!==s?.index&&(i=B.nextNode(),a++)}return B.currentNode=T,r}p(e){let t=0;for(let n of this._$AV)n!==void 0&&(n.strings===void 0?n._$AI(e[t]):(n._$AI(e,n,t),t+=n.strings.length-2)),t++}},W=class e{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(e,t,n,r){this.type=2,this._$AH=R,this._$AN=void 0,this._$AA=e,this._$AB=t,this._$AM=n,this.options=r,this._$Cv=r?.isConnected??!0}get parentNode(){let e=this._$AA.parentNode,t=this._$AM;return t!==void 0&&e?.nodeType===11&&(e=t.parentNode),e}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(e,t=this){e=U(this,e,t),D(e)?e===R||e==null||e===``?(this._$AH!==R&&this._$AR(),this._$AH=R):e!==this._$AH&&e!==L&&this._(e):e._$litType$===void 0?e.nodeType===void 0?se(e)?this.k(e):this._(e):this.T(e):this.$(e)}O(e){return this._$AA.parentNode.insertBefore(e,this._$AB)}T(e){this._$AH!==e&&(this._$AR(),this._$AH=this.O(e))}_(e){this._$AH!==R&&D(this._$AH)?this._$AA.nextSibling.data=e:this.T(T.createTextNode(e)),this._$AH=e}$(e){let{values:t,_$litType$:n}=e,r=typeof n==`number`?this._$AC(e):(n.el===void 0&&(n.el=H.createElement(V(n.h,n.h[0]),this.options)),n);if(this._$AH?._$AD===r)this._$AH.p(t);else{let e=new ue(r,this),n=e.u(this.options);e.p(t),this.T(n),this._$AH=e}}_$AC(e){let t=z.get(e.strings);return t===void 0&&z.set(e.strings,t=new H(e)),t}k(t){O(this._$AH)||(this._$AH=[],this._$AR());let n=this._$AH,r,i=0;for(let a of t)i===n.length?n.push(r=new e(this.O(E()),this.O(E()),this,this.options)):r=n[i],r._$AI(a),i++;i<n.length&&(this._$AR(r&&r._$AB.nextSibling,i),n.length=i)}_$AR(e=this._$AA.nextSibling,t){for(this._$AP?.(!1,!0,t);e!==this._$AB;){let t=b(e).nextSibling;b(e).remove(),e=t}}setConnected(e){this._$AM===void 0&&(this._$Cv=e,this._$AP?.(e))}},G=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(e,t,n,r,i){this.type=1,this._$AH=R,this._$AN=void 0,this.element=e,this.name=t,this._$AM=r,this.options=i,n.length>2||n[0]!==``||n[1]!==``?(this._$AH=Array(n.length-1).fill(new String),this.strings=n):this._$AH=R}_$AI(e,t=this,n,r){let i=this.strings,a=!1;if(i===void 0)e=U(this,e,t,0),a=!D(e)||e!==this._$AH&&e!==L,a&&(this._$AH=e);else{let r=e,o,s;for(e=i[0],o=0;o<i.length-1;o++)s=U(this,r[n+o],t,o),s===L&&(s=this._$AH[o]),a||=!D(s)||s!==this._$AH[o],s===R?e=R:e!==R&&(e+=(s??``)+i[o+1]),this._$AH[o]=s}a&&!r&&this.j(e)}j(e){e===R?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,e??``)}},de=class extends G{constructor(){super(...arguments),this.type=3}j(e){this.element[this.name]=e===R?void 0:e}},fe=class extends G{constructor(){super(...arguments),this.type=4}j(e){this.element.toggleAttribute(this.name,!!e&&e!==R)}},pe=class extends G{constructor(e,t,n,r,i){super(e,t,n,r,i),this.type=5}_$AI(e,t=this){if((e=U(this,e,t,0)??R)===L)return;let n=this._$AH,r=e===R&&n!==R||e.capture!==n.capture||e.once!==n.once||e.passive!==n.passive,i=e!==R&&(n===R||r);r&&this.element.removeEventListener(this.name,this,n),i&&this.element.addEventListener(this.name,this,e),this._$AH=e}handleEvent(e){typeof this._$AH==`function`?this._$AH.call(this.options?.host??this.element,e):this._$AH.handleEvent(e)}},me=class{constructor(e,t,n){this.element=e,this.type=6,this._$AN=void 0,this._$AM=t,this.options=n}get _$AU(){return this._$AM._$AU}_$AI(e){U(this,e)}},he=y.litHtmlPolyfillSupport;he?.(H,W),(y.litHtmlVersions??=[]).push(`3.3.3`);var ge=(e,t,n)=>{let r=n?.renderBefore??t,i=r._$litPart$;if(i===void 0){let e=n?.renderBefore??null;r._$litPart$=i=new W(t.insertBefore(E(),e),e,void 0,n??{})}return i._$AI(e),i},K=globalThis,q=class extends v{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let e=super.createRenderRoot();return this.renderOptions.renderBefore??=e.firstChild,e}update(e){let t=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(e),this._$Do=ge(t,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return L}};q._$litElement$=!0,q.finalized=!0,K.litElementHydrateSupport?.({LitElement:q});var _e=K.litElementPolyfillSupport;_e?.({LitElement:q}),(K.litElementVersions??=[]).push(`4.2.2`);var J={title:`Batteries`,cards:`Cards`,table:`Table`,filters:`Filters`,lowOnly:`Low batteries only`,search:`Search`,close:`Close`,details:`Details`,room:`Room`,device:`Device`,unplaced:`No room`,unassigned:`Sources awaiting assignment`,unlinked:`Unlinked source`,status:`Status`,availability:`Availability`,reading:`Battery sources`,countOne:`{count} matching item`,countOther:`{count} matching items`,home:`Home Assistant home`,empty:`No batteries match these filters.`,loading:`Loading batteries…`,offline:`Battery inventory is unavailable.`,loadError:`Could not connect to the battery inventory.`,saveError:`Could not save this assignment.`,normal:`Normal`,low:`Low`,critical:`Critical`,unknown:`Unknown`,unavailable:`Unavailable`,complete:`Complete`,partial:`Partial data`,no_data:`No data`,binary:`Battery-low indicator`,percent:`Battery level`,assignment:`Battery set name`,assignHelp:`Use the same name for sources that measure the same physical set.`,save:`Save`,reset:`Automatic assignment`,previous:`Previous page`,next:`Next page`,toggleSort:`Change device name sort order`,pagination:`Results pages`,level:`Battery level`,states:`Battery status`,rooms:`Room`,kinds:`Monitoring type`,origins:`Source integration`,assignments:`Assignment`,assigned:`Assigned`,pending:`Pending assignment`,combined:`Combined`,range:`Percentage range`,minimum:`Minimum`,maximum:`Maximum`,invalidRange:`The maximum must be at least the minimum.`,resetFilters:`Reset`,cancel:`Cancel`,apply:`Apply filters`,configure:`Configure source`,createSet:`Create a battery set`,back:`Back to information`,presentation:`Display preferences`,grouped:`Group cards by room`,dense:`Compact display`,indicators:`Show battery counts`,cardsOrder:`Sort cards by`,reverse:`Descending`,columns:`Table columns`,moveEarlier:`Move earlier`,clearSearch:`Clear search text`,clearFilters:`Clear filters`,noInventory:`No batteries detected.`,devicesCount:`Devices`,setsCount:`Battery sets`,sourcesCount:`Unassigned sources`,configureDevice:`Device settings`},Y={en:J,es:{title:`Baterías`,cards:`Tarjetas`,table:`Tabla`,filters:`Filtros`,lowOnly:`Solo baterías bajas`,search:`Buscar`,close:`Cerrar`,details:`Detalles`,room:`Habitación`,device:`Dispositivo`,unplaced:`Sin habitación`,unassigned:`Fuentes pendientes de asignar`,unlinked:`Fuente sin dispositivo`,status:`Estado`,availability:`Disponibilidad`,reading:`Fuentes de batería`,countOne:`{count} resultado`,countOther:`{count} resultados`,home:`Inicio de Home Assistant`,empty:`Ninguna batería coincide con estos filtros.`,loading:`Cargando baterías…`,offline:`El inventario de baterías no está disponible.`,loadError:`No se pudo conectar al inventario de baterías.`,saveError:`No se pudo guardar la asignación.`,normal:`Normal`,low:`Baja`,critical:`Crítica`,unknown:`Desconocido`,unavailable:`No disponible`,complete:`Completa`,partial:`Datos parciales`,no_data:`Sin datos`,binary:`Indicador de batería baja`,percent:`Nivel de batería`,assignment:`Nombre del conjunto de baterías`,assignHelp:`Usa el mismo nombre para las fuentes que miden el mismo conjunto físico.`,save:`Guardar`,reset:`Asignación automática`,previous:`Página anterior`,next:`Página siguiente`,toggleSort:`Cambiar el orden por nombre del dispositivo`,pagination:`Páginas de resultados`,level:`Nivel de batería`,states:`Estado de batería`,rooms:`Habitación`,kinds:`Tipo de supervisión`,origins:`Integración de origen`,assignments:`Asignación`,assigned:`Asignadas`,pending:`Pendiente de asignar`,combined:`Combinada`,range:`Rango de porcentaje`,minimum:`Mínimo`,maximum:`Máximo`,invalidRange:`El máximo debe ser igual o mayor que el mínimo.`,resetFilters:`Restablecer`,cancel:`Cancelar`,apply:`Aplicar filtros`,configure:`Configurar fuente`,createSet:`Crear un conjunto`,back:`Volver a la información`,presentation:`Preferencias de presentación`,grouped:`Agrupar tarjetas por habitación`,dense:`Vista compacta`,indicators:`Mostrar recuentos de baterías`,cardsOrder:`Ordenar tarjetas por`,reverse:`Descendente`,columns:`Columnas de la tabla`,moveEarlier:`Mover hacia delante`,clearSearch:`Borrar texto de búsqueda`,clearFilters:`Limpiar filtros`,noInventory:`No se han detectado baterías.`,devicesCount:`Dispositivos`,setsCount:`Conjuntos`,sourcesCount:`Fuentes sin asignar`,configureDevice:`Configuración del dispositivo`}},X=`device_battery_manager`,ve=100,Z=[`device`,`room`,`level`,`status`],Q={view:`cards`,columns:Z,dense:!1,grouped:!0,indicators:!0,cards:`device`,cardDescending:!1,table:`device`,tableDescending:!1},ye=[`states`,`availability`,`rooms`,`kinds`,`origins`,`assignments`],be={cards:`M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z`,table:`M3 4h18v16H3z M3 9h18 M3 14h18 M9 9v11`,filters:`M4 5h16l-6 7v5l-4 2v-7z`,search:`M10 3a7 7 0 1 0 0 14 7 7 0 0 0 0-14z M15 15l6 6`,close:`M5 5l14 14M19 5L5 19`,settings:`M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8z M10 3h4l1 3 3 1 3 1v4l-3 1-1 3-1 4h-4l-1-3-3-1-3-1v-4l3-1 1-3z`,battery:`M8 5h8v16H8z M10 3h4`,low:`M12 3 2 21h20z M12 9v5m0 3v1`,critical:`M6 3h12l3 3v12l-3 3H6l-3-3V6z M12 7v7m0 3v1`,normal:`M4 12l5 5L20 6`,unknown:`M9 8a3 3 0 1 1 4 3c-1 1-1 2-1 3m0 3v1`,unavailable:`M4 12h16`},$=e=>I`
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor"
    stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
    <path d=${be[e]}></path>
  </svg>`,xe=e=>e.device_id??e.unassigned[0]?.id??``,Se=class extends q{static properties={hass:{attribute:!1},narrow:{type:Boolean},snapshot:{state:!0},failed:{state:!0},preferences:{state:!0},filters:{state:!0},searchDraft:{state:!0},editing:{state:!0},configuring:{state:!0},editorChoice:{state:!0},offset:{state:!0},selected:{state:!0},saving:{state:!0},saveFailed:{state:!0}};static styles=o`
    :host {
      display: block;
      color: var(--primary-text-color, #202124);
      background: var(--primary-background-color, #fff);
      min-block-size: 100%;
      color-scheme: light dark;
    }
    main { padding: clamp(1rem, 3vw, 2rem); max-inline-size: 90rem; margin-inline: auto; }
    a { color: inherit; display: inline-flex; min-block-size: 2.75rem; align-items: center; }
    h1 { margin: 0; font-size: 1.35rem; }
    h2 { font-size: 1.15rem; }
    button, input, select {
      font: inherit; color: inherit; background: var(--card-background-color, Canvas);
      border: 1px solid var(--divider-color, GrayText); border-radius: .5rem;
      padding: .5rem .75rem; min-block-size: 2.75rem;
    }
    button { cursor: pointer; }
    button:disabled { cursor: default; opacity: .65; }
    button[aria-pressed="true"] { border-color: currentColor; font-weight: 700; }
    :focus-visible { outline: 2px solid currentColor; outline-offset: 3px; }
    .controls { display: flex; flex-wrap: wrap; align-items: center; gap: .55rem; }
    .summary, .meta { color: var(--secondary-text-color, GrayText); }
    .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(14rem, 100%), 1fr)); gap: .65rem; }
    .card { text-align: start; padding: .65rem; max-inline-size: 21rem; display: grid; gap: .4rem; overflow-wrap: anywhere; }
    .table { overflow: auto; max-block-size: 72vh; }
    thead th { position: sticky; inset-block-start: 0; z-index: 1; background: var(--secondary-background-color, Canvas); }
    tbody tr:hover { background: var(--secondary-background-color, Canvas); }
    .dense th, .dense td { padding-block: .1rem; }
    .dense .card { padding: .35rem; gap: .2rem; }
    .search, .status, .level, strong, .link, .dialog-header, .icon {
      display: flex; align-items: center; gap: .4rem;
    }
    .search { flex: 1 1 12rem; min-inline-size: 0; max-inline-size: 30rem; }
    .search input { min-inline-size: 0; flex: 1; }
    .icon { justify-content: center; min-inline-size: 2.75rem; }
    svg { flex: none; }
    .link { border-color: transparent; background: transparent; padding-inline: .2rem; text-align: start; }
    .status[data-status="low"] svg { color: var(--warning-color, currentColor); }
    .status[data-status="critical"] svg { color: var(--error-color, currentColor); }
    .status[data-status="normal"] svg { color: var(--success-color, currentColor); }
    meter { inline-size: 4.5rem; block-size: .75rem; accent-color: var(--primary-color, Highlight); }
    .level { font-variant-numeric: tabular-nums; white-space: nowrap; }
    .dialog-header h2 { flex: 1; margin: 0; }
    .facets { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 12rem), 1fr)); gap: .4rem; }
    .sources { padding: 0; list-style: none; }
    .sources li { display: grid; gap: .2rem; border-block-end: 1px solid var(--divider-color, GrayText); padding-block: .4rem; }
    .sources .icon { justify-self: start; }
    .primary { color: var(--text-primary-color, HighlightText); background: var(--primary-color, Highlight); }
    .detail-level { font-size: 1.15rem; }
    small { display: block; color: var(--secondary-text-color, GrayText); }
    table { border-collapse: separate; border-spacing: 0; inline-size: 100%; }
    th, td { padding: .55rem; text-align: start; border-block-end: 1px solid var(--divider-color, GrayText); }
    .pagination { margin-block-start: 1.25rem; }
    dialog {
      border: 1px solid var(--divider-color, GrayText); border-radius: 1rem;
      padding: 1rem; color: inherit; background: var(--card-background-color, Canvas);
      inline-size: min(32rem, calc(100% - 3rem)); max-block-size: 80vh;
    }
    dialog::backdrop { background: rgb(0 0 0 / .55); }
    label { display: grid; gap: .35rem; margin-block: .65rem; }
    label.checkbox { display: flex; align-items: center; min-block-size: 2.75rem; }
    input[type="checkbox"] { min-block-size: 1.25rem; min-inline-size: 1.25rem; }
    fieldset { margin-block: .8rem; border: 1px solid var(--divider-color, GrayText); border-radius: .55rem; }
    legend { overflow-wrap: anywhere; }
  `;search=``;debounce;preferencesUser;connection;generation=0;unsubscribe;constructor(){super(),this.narrow=!1,this.preferences=Q,this.filters={},this.searchDraft=``,this.editorChoice=``,this.configuring=!1,this.offset=0,this.selected=``,this.failed=!1,this.saving=!1,this.saveFailed=!1}connectedCallback(){super.connectedCallback(),this.hass&&this.subscribe()}disconnectedCallback(){super.disconnectedCallback(),this.stop(),clearTimeout(this.debounce),this.connection=void 0}shouldUpdate(e){if(e.size!==1||!e.has(`hass`))return!0;let t=e.get(`hass`);return t?.connection!==this.hass?.connection||(t?.locale?.language||t?.language)!==this.locale||t?.user?.is_admin!==this.hass?.user?.is_admin||t?.user?.id!==this.hass?.user?.id}updated(){let e=this.hass?.user?.id,t=this.preferencesUser!==e;t&&(this.preferencesUser=e,this.preferences=this.readPreferences()),this.hass&&(t||this.connection!==this.hass.connection)&&this.refreshQuery()}stop(){this.generation++,this.unsubscribe&&this.unsubscribe().catch(()=>void 0),this.unsubscribe=void 0}subscribe(){if(!this.hass||!this.isConnected)return;this.stop(),this.connection=this.hass.connection;let e=this.generation;this.failed=!1,this.connection.subscribeMessage(t=>{e===this.generation&&(this.snapshot=t,t.available&&!t.items.length&&this.offset>0&&this.go(-100))},{type:`${X}/subscribe_inventory`,offset:this.offset,limit:ve,search:this.search,filters:this.filters,summary:!0,order_by:this.orderBy,sort:this.descending?`desc`:`asc`}).then(t=>{e===this.generation?this.unsubscribe=t:t().catch(()=>void 0)}).catch(()=>{e===this.generation&&(this.failed=!0)})}go(e){this.offset=Math.max(0,this.offset+e),this.snapshot=void 0,this.subscribe()}refreshQuery(){this.offset=0,this.snapshot=void 0,this.subscribe()}get orderBy(){return this.preferences[this.preferences.view]}get descending(){return this.preferences.view===`cards`?this.preferences.cardDescending:this.preferences.tableDescending}readPreferences(){if(!this.preferencesUser)return Q;try{let e=JSON.parse(localStorage.getItem(`${X}:view:${this.preferencesUser}`)||`{}`),t=[...new Set((Array.isArray(e.columns)?e.columns:Z).filter(e=>Z.includes(e)))];return{view:e.view===`table`?`table`:`cards`,columns:[...t,...Z.filter(e=>(e===`device`||e===`status`)&&!t.includes(e))],dense:e.dense===!0,grouped:e.grouped!==!1,indicators:e.indicators!==!1,cards:e.cards&&Z.includes(e.cards)?e.cards:`device`,table:e.table&&Z.includes(e.table)?e.table:`device`,cardDescending:e.cardDescending===!0,tableDescending:e.tableDescending===!0}}catch{return Q}}setPreferences(e){let t=this.orderBy,n=this.descending;if(this.preferences={...this.preferences,...e},this.preferencesUser)try{localStorage.setItem(`${X}:view:${this.preferencesUser}`,JSON.stringify(this.preferences))}catch{}(t!==this.orderBy||n!==this.descending)&&this.refreshQuery()}setOrder(e){let t=e===this.orderBy&&!this.descending;this.setPreferences(this.preferences.view===`cards`?{cards:e,cardDescending:t}:{table:e,tableDescending:t})}setSearch(e,t=!1){this.searchDraft=e,clearTimeout(this.debounce);let n=()=>{let e=this.searchDraft.trim();e!==this.search&&(this.search=e,this.refreshQuery())};t?n():this.debounce=setTimeout(n,220)}clearFilters(){clearTimeout(this.debounce),this.search=this.searchDraft=``,this.filters={},this.refreshQuery()}get locale(){return this.hass?.locale?.language||this.hass?.language||`en`}t(e){return(Y[this.locale]??Y[this.locale.split(`-`)[0]]??J)[e]}itemTitle(e){return e.name||e.unassigned[0]?.name||e.unassigned[0]?.entity_id||this.t(`device`)}area(e){return e.area?.name??this.t(`unplaced`)}sourceName(e){return e.name||e.entity_id}level(e){if(e==null)return R;let t=new Intl.NumberFormat(this.locale,{style:`percent`,maximumFractionDigits:1}).format(e/100);return I`<span class="level"><meter min="0" max="100" .value=${e}
      aria-label=${this.t(`level`)}></meter><span>${t}</span></span>`}status(e,t){return I`<span class="status" data-status=${e}>${$(e)}${this.t(e)}</span>
      ${t===`partial`?I`<small>${this.t(`partial`)}</small>`:R}`}statusFor(e){return I`${this.status(e.status,e.availability)}
      ${e.unassigned.length?I`<small>${this.t(`unassigned`)}</small>`:R}`}iconButton(e,t,n){return I`<button class="icon" type="button" aria-label=${t} title=${t}
      @click=${n}>${$(e)}</button>`}dialogHeader(e,t=R){return I`<header class="dialog-header"><h2>${e}</h2><span>${t}</span>
      ${this.iconButton(`close`,this.t(`close`),()=>this.closeDialog())}</header>`}closeDialog(){this.renderRoot.querySelector(`dialog[open]`)?.close()}filterLabel(e,t){return e===`rooms`?this.snapshot?.summary?.rooms[t]??this.t(`unplaced`):e===`origins`?t:this.t(t)}applyFilters(e){e.preventDefault();let t=new FormData(e.currentTarget),n={};for(let e of ye){let r=t.getAll(e).map(String);r.length&&(n[e]=r)}for(let e of[`minimum`,`maximum`]){let r=t.get(e);r&&(n[e]=Number(r))}if((n.minimum??0)>(n.maximum??100)){let t=e.currentTarget.elements.namedItem(`maximum`);t instanceof HTMLInputElement&&(t.setCustomValidity(this.t(`invalidRange`)),t.reportValidity())}else clearTimeout(this.debounce),this.search=this.searchDraft.trim(),this.filters=n,this.closeDialog(),this.refreshQuery()}renderFilters(){return I`<dialog id="filters" aria-label=${this.t(`filters`)}>
      ${this.dialogHeader(this.t(`filters`))}
      <form @submit=${this.applyFilters}>
        <div class="facets">${ye.map(e=>{let t=[...new Set([...this.snapshot?.summary?.options[e]??[],...this.filters[e]??[]])];return t.length?I`<fieldset><legend>${this.t(e)}</legend>
            ${t.map(t=>I`
              <label class="checkbox"><input type="checkbox" name=${e} .value=${t}
                .checked=${this.filters[e]?.includes(t)??!1}>
                ${this.filterLabel(e,t)}</label>`)}
          </fieldset>`:R})}</div>
        <fieldset><legend>${this.t(`range`)}</legend><div class="controls">
          ${[`minimum`,`maximum`].map(e=>I`
            <label>${this.t(e)}<input name=${e} type="number" min="0" max="100"
              .value=${String(this.filters[e]??``)}
              @input=${e=>{let t=e.currentTarget.form?.elements.namedItem(`maximum`);t instanceof HTMLInputElement&&t.setCustomValidity(``)}}></label>`)}
        </div></fieldset>
        <footer class="controls">
          <button type="button" @click=${e=>{e.currentTarget.form?.querySelectorAll(`input`).forEach(e=>{e.type===`checkbox`?e.checked=!1:(e.value=``,e.setCustomValidity(``))})}}>${this.t(`resetFilters`)}</button>
          <button type="button" @click=${()=>this.closeDialog()}>${this.t(`cancel`)}</button>
          <button class="primary" type="submit">${this.t(`apply`)}</button>
        </footer>
      </form>
    </dialog>`}showDialog(e){this.renderRoot.querySelector(`#${e}`)?.showModal()}async openDetails(e){this.selected=xe(e),this.configuring=!1,this.editing=void 0,this.saveFailed=!1,await this.updateComplete,this.showDialog(`details`)}async assign(e,t){this.saving=!0,this.saveFailed=!1;try{await this.hass?.callWS({type:`${X}/assign_source`,source_id:e.id,assignment:t}),this.editing=void 0}catch{this.saveFailed=!0}finally{this.saving=!1}}openFilters(){this.renderRoot.querySelectorAll(`#filters input`).forEach(e=>{e.type===`checkbox`?e.checked=this.filters[e.name]?.includes(e.value)??!1:(e.value=String(this.filters[e.name]??``),e.setCustomValidity(``))}),this.showDialog(`filters`)}renderSource(e,t,n){return I`<li><strong>${this.sourceName(e)}</strong>
      <small>${this.t(e.kind)}${e.origin?` · ${e.origin}`:``}</small>
      ${this.level(e.percent)} ${this.status(e.status)}
      ${this.configuring&&this.hass?.user?.is_admin&&t.device_id?this.iconButton(`settings`,`${this.t(`configure`)}: ${this.sourceName(e)}`,()=>{this.editing=e,this.editorChoice=n===null?t.unassigned.includes(e)?`pending`:`automatic`:`existing:${n}`,this.updateComplete.then(()=>this.renderRoot.querySelector(`#assignment-choice`)?.focus())}):R}</li>`}renderDetails(e){let t=this.editing,n=[...new Set(e?.sets.flatMap(e=>e.assignment_id?[e.assignment_id]:[])??[])];return I`<dialog id="details" aria-label=${e?this.itemTitle(e):this.t(`details`)}
      @close=${()=>{this.editing=void 0,this.configuring=!1}}>
      ${this.dialogHeader(e?this.itemTitle(e):this.t(`details`),I`
        ${this.hass?.user?.is_admin&&e?.device_id?this.iconButton(`settings`,this.t(this.configuring?`back`:`configureDevice`),()=>{this.configuring=!this.configuring,this.editing=void 0}):$(`battery`)}
      `)}
      ${e?I`
        ${e.area||e.manufacturer||e.model?I`<p class="meta">
          ${[e.area?.name,e.manufacturer,e.model].filter(Boolean).join(` · `)}</p>`:R}
        ${t&&this.hass?.user?.is_admin&&e.device_id?I`
          <form @submit=${e=>{e.preventDefault();let n=new FormData(e.currentTarget),r=String(n.get(`choice`)),i=r===`new`?String(n.get(`name`)).trim():``;(r!==`new`||i)&&this.assign(t,r===`new`?i:r.startsWith(`existing:`)?r.slice(9):r===`pending`?``:null)}}>
            <h3>${this.t(`configure`)} · ${this.sourceName(t)}</h3>
            <label>${this.t(`assignment`)}<select id="assignment-choice" name="choice"
              .value=${this.editorChoice}
              @change=${e=>this.editorChoice=e.target.value}>
              <option value="automatic">${this.t(`reset`)}</option>
              <option value="pending">${this.t(`pending`)}</option>
              ${n.map(e=>I`<option value=${`existing:${e}`}>${e}</option>`)}
              <option value="new">${this.t(`createSet`)}</option>
            </select></label>
            ${this.editorChoice===`new`?I`
              <label>${this.t(`assignment`)}<input name="name" maxlength="48" required></label>`:R}
            <footer class="controls">
              <button type="button" @click=${()=>this.editing=void 0}>${this.t(`back`)}</button>
              <button class="primary" type="submit" ?disabled=${this.saving}>${this.t(`save`)}</button>
            </footer>
          </form>`:I`
          ${this.configuring?I`<h3>${this.t(`configureDevice`)}</h3>`:I`
            <div class="detail-level">${this.level(e.level)} ${this.statusFor(e)}</div>
            <p>${this.t(e.kind)} · ${this.t(e.availability)}</p>`}
          <h3>${this.t(`reading`)}</h3>
          ${e.sets.map(t=>I`
            ${t.assignment_id?I`<h4>${t.assignment_id}</h4>`:R}
            <ul class="sources">${t.sources.map(n=>this.renderSource(n,e,t.assignment_id))}</ul>`)}
          ${e.unassigned.length?I`<h4>${this.t(`unassigned`)}</h4>
            <ul class="sources">${e.unassigned.map(t=>this.renderSource(t,e,null))}</ul>`:R}
        `}
      `:R}
      ${this.saveFailed?I`<p role="alert">${this.t(`saveError`)}</p>`:R}
    </dialog>`}renderPreferences(){return I`<dialog id="presentation" aria-label=${this.t(`presentation`)}>
      ${this.dialogHeader(this.t(`presentation`))}
      ${[`grouped`,`dense`,`indicators`].map(e=>I`<label class="checkbox">
        <input type="checkbox" .checked=${this.preferences[e]} @change=${t=>this.setPreferences({[e]:t.target.checked})}>
        ${this.t(e)}</label>`)}
      <label>${this.t(`cardsOrder`)}<select .value=${this.preferences.cards}
        @change=${e=>this.setPreferences({cards:e.target.value})}>
        ${Z.map(e=>I`<option value=${e}>${this.t(e)}</option>`)}
      </select></label>
      <label class="checkbox"><input type="checkbox" .checked=${this.preferences.cardDescending}
        @change=${e=>this.setPreferences({cardDescending:e.target.checked})}>${this.t(`reverse`)}</label>
      <fieldset><legend>${this.t(`columns`)}</legend>
        ${[`room`,`level`].map(e=>I`<label class="checkbox">
          <input type="checkbox" .checked=${this.preferences.columns.includes(e)}
            @change=${t=>this.setPreferences({columns:t.target.checked?[...this.preferences.columns,e]:this.preferences.columns.filter(t=>t!==e)})}>${this.t(e)}</label>`)}
        <ol>${this.preferences.columns.map((e,t)=>I`<li>
          ${this.t(e)} ${t?I`<button type="button"
            aria-label=${`${this.t(`moveEarlier`)}: ${this.t(e)}`}
            @click=${()=>{let e=[...this.preferences.columns];[e[t-1],e[t]]=[e[t],e[t-1]],this.setPreferences({columns:e})}}>↑</button>`:R}</li>`)}</ol>
      </fieldset>
    </dialog>`}cell(e,t){switch(t){case`device`:return I`<th scope="row"><button class="link" aria-haspopup="dialog"
        @click=${()=>void this.openDetails(e)}>${$(`battery`)}${this.itemTitle(e)}</button></th>`;case`room`:return I`<td>${this.area(e)}</td>`;case`level`:return I`<td>${this.level(e.level)}</td>`;case`status`:return I`<td>${this.statusFor(e)}</td>`}}render(){let e=/^(ar|fa|he|ur|yi|ps|sd)(-|$)/i.test(this.locale),t=this.snapshot?.items??[],n=new Map;for(let e of t){let t=this.preferences.grouped?e.area?.id??``:``,r=n.get(t);r?r.items.push(e):n.set(t,{name:this.area(e),items:[e]})}let r=t.find(e=>xe(e)===this.selected),i=this.snapshot?.total??0,a=new Intl.NumberFormat(this.locale),o=new Intl.PluralRules(this.locale).select(i),s=this.t(o===`one`?`countOne`:`countOther`).replace(`{count}`,a.format(i)),c=Object.keys(this.filters).length,l=this.snapshot?.summary;return I`
      <main lang=${this.locale} dir=${e?`rtl`:`ltr`} class=${this.preferences.dense?`dense`:``}>
        ${this.narrow?I`<a href="/">${this.t(`home`)}</a>`:R}
        <header class="controls top">
          <h1>${this.t(`title`)}</h1>
          <div class="search">${$(`search`)}<input type="search" maxlength="128"
            aria-label=${this.t(`search`)} placeholder=${this.t(`search`)} .value=${this.searchDraft}
            @input=${e=>this.setSearch(e.target.value)}>
            ${this.searchDraft?this.iconButton(`close`,this.t(`clearSearch`),()=>{this.setSearch(``,!0),this.renderRoot.querySelector(`input[type=search]`)?.focus()}):R}
          </div>
          ${[`cards`,`table`].map(e=>I`<button class="icon" type="button"
            aria-label=${this.t(e)} title=${this.t(e)} aria-pressed=${this.preferences.view===e}
            @click=${()=>this.setPreferences({view:e})}>${$(e)}</button>`)}
          <button type="button" class="icon" aria-haspopup="dialog"
            aria-label=${c?`${this.t(`filters`)} (${a.format(c)})`:this.t(`filters`)}
            title=${this.t(`filters`)} @click=${()=>this.openFilters()}>
            ${$(`filters`)}${c?a.format(c):R}</button>
          ${this.iconButton(`settings`,this.t(`presentation`),()=>this.showDialog(`presentation`))}
          ${c||this.searchDraft?I`<button class="link" type="button"
            @click=${()=>this.clearFilters()}>${this.t(`clearFilters`)}</button>`:R}
        </header>
        <div class="controls summary">
          <p role="status">${this.failed?this.t(`loadError`):this.snapshot?this.snapshot.available?i?s:l?.inventory?this.t(`empty`):this.t(`noInventory`):this.t(`offline`):this.t(`loading`)}</p>
          ${this.preferences.indicators&&l?I`
            <span class="status" data-status="low">${$(`low`)}${this.t(`low`)} ${a.format(l.counts.low)}</span>
            <span class="status" data-status="critical">${$(`critical`)}${this.t(`critical`)} ${a.format(l.counts.critical)}</span>
            <span>${this.t(`devicesCount`)} ${a.format(l.counts.devices)} ·
              ${this.t(`setsCount`)} ${a.format(l.counts.sets)} ·
              ${this.t(`sourcesCount`)} ${a.format(l.counts.pending)}</span>`:R}
        </div>
        ${this.preferences.view===`cards`?[...n.values()].map(({name:e,items:t})=>I`
          <section>${this.preferences.grouped?I`<h2>${e}</h2>`:R}
            <div class="grid">${t.map(e=>I`
              <button class="card" aria-haspopup="dialog" @click=${()=>void this.openDetails(e)}>
                <strong>${$(`battery`)}${this.itemTitle(e)}</strong>
                ${this.level(e.level)}${this.statusFor(e)}
              </button>`)}</div></section>`):t.length?I`
          <div class="table"><table>
            <thead><tr>${this.preferences.columns.map(e=>I`
              <th scope="col" aria-sort=${this.orderBy===e?this.descending?`descending`:`ascending`:`none`}>
                <button class="link" @click=${()=>this.setOrder(e)}>
                  ${this.t(e)}<span aria-hidden="true">${this.orderBy===e?this.descending?`↓`:`↑`:`↕`}</span>
                </button></th>`)}</tr></thead>
            <tbody>${t.map(e=>I`<tr>${this.preferences.columns.map(t=>this.cell(e,t))}</tr>`)}</tbody>
          </table></div>`:R}
        ${this.offset||this.snapshot?.next_offset!=null?I`
          <nav class="controls pagination" aria-label=${this.t(`pagination`)}>
            <button ?disabled=${this.offset===0} @click=${()=>this.go(-100)}>${this.t(`previous`)}</button>
            <button ?disabled=${this.snapshot?.next_offset==null} @click=${()=>this.go(ve)}>${this.t(`next`)}</button>
          </nav>`:R}
        ${this.renderFilters()}${this.renderPreferences()}${this.renderDetails(r)}
      </main>`}};customElements.get(`device-battery-manager-panel`)||customElements.define(`device-battery-manager-panel`,Se);