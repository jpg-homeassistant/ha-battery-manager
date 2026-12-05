// node_modules/@lit/reactive-element/css-tag.js
var e = globalThis, t = e.ShadowRoot && (e.ShadyCSS === void 0 || e.ShadyCSS.nativeShadow) && "adoptedStyleSheets" in Document.prototype && "replace" in CSSStyleSheet.prototype, n = Symbol(), r = /* @__PURE__ */ new WeakMap(), i = class {
	constructor(e, t, r) {
		if (this._$cssResult$ = !0, r !== n) throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");
		this.cssText = e, this.t = t;
	}
	get styleSheet() {
		let e = this.o, n = this.t;
		if (t && e === void 0) {
			let t = n !== void 0 && n.length === 1;
			t && (e = r.get(n)), e === void 0 && ((this.o = e = new CSSStyleSheet()).replaceSync(this.cssText), t && r.set(n, e));
		}
		return e;
	}
	toString() {
		return this.cssText;
	}
}, a = (e) => new i(typeof e == "string" ? e : e + "", void 0, n), o = (e, ...t) => new i(e.length === 1 ? e[0] : t.reduce((t, n, r) => t + ((e) => {
	if (!0 === e._$cssResult$) return e.cssText;
	if (typeof e == "number") return e;
	throw Error("Value passed to 'css' function must be a 'css' function result: " + e + ". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.");
})(n) + e[r + 1], e[0]), e, n), s = (n, r) => {
	if (t) n.adoptedStyleSheets = r.map((e) => e instanceof CSSStyleSheet ? e : e.styleSheet);
	else for (let t of r) {
		let r = document.createElement("style"), i = e.litNonce;
		i !== void 0 && r.setAttribute("nonce", i), r.textContent = t.cssText, n.appendChild(r);
	}
}, c = t ? (e) => e : (e) => e instanceof CSSStyleSheet ? ((e) => {
	let t = "";
	for (let n of e.cssRules) t += n.cssText;
	return a(t);
})(e) : e, { is: l, defineProperty: u, getOwnPropertyDescriptor: d, getOwnPropertyNames: ee, getOwnPropertySymbols: te, getPrototypeOf: ne } = Object, f = globalThis, p = f.trustedTypes, re = p ? p.emptyScript : "", ie = f.reactiveElementPolyfillSupport, m = (e, t) => e, h = {
	toAttribute(e, t) {
		switch (t) {
			case Boolean:
				e = e ? re : null;
				break;
			case Object:
			case Array: e = e == null ? e : JSON.stringify(e);
		}
		return e;
	},
	fromAttribute(e, t) {
		let n = e;
		switch (t) {
			case Boolean:
				n = e !== null;
				break;
			case Number:
				n = e === null ? null : Number(e);
				break;
			case Object:
			case Array: try {
				n = JSON.parse(e);
			} catch {
				n = null;
			}
		}
		return n;
	}
}, g = (e, t) => !l(e, t), _ = {
	attribute: !0,
	type: String,
	converter: h,
	reflect: !1,
	useDefault: !1,
	hasChanged: g
};
Symbol.metadata ??= Symbol("metadata"), f.litPropertyMetadata ??= /* @__PURE__ */ new WeakMap();
var v = class extends HTMLElement {
	static addInitializer(e) {
		this._$Ei(), (this.l ??= []).push(e);
	}
	static get observedAttributes() {
		return this.finalize(), this._$Eh && [...this._$Eh.keys()];
	}
	static createProperty(e, t = _) {
		if (t.state && (t.attribute = !1), this._$Ei(), this.prototype.hasOwnProperty(e) && ((t = Object.create(t)).wrapped = !0), this.elementProperties.set(e, t), !t.noAccessor) {
			let n = Symbol(), r = this.getPropertyDescriptor(e, n, t);
			r !== void 0 && u(this.prototype, e, r);
		}
	}
	static getPropertyDescriptor(e, t, n) {
		let { get: r, set: i } = d(this.prototype, e) ?? {
			get() {
				return this[t];
			},
			set(e) {
				this[t] = e;
			}
		};
		return {
			get: r,
			set(t) {
				let a = r?.call(this);
				i?.call(this, t), this.requestUpdate(e, a, n);
			},
			configurable: !0,
			enumerable: !0
		};
	}
	static getPropertyOptions(e) {
		return this.elementProperties.get(e) ?? _;
	}
	static _$Ei() {
		if (this.hasOwnProperty(m("elementProperties"))) return;
		let e = ne(this);
		e.finalize(), e.l !== void 0 && (this.l = [...e.l]), this.elementProperties = new Map(e.elementProperties);
	}
	static finalize() {
		if (this.hasOwnProperty(m("finalized"))) return;
		if (this.finalized = !0, this._$Ei(), this.hasOwnProperty(m("properties"))) {
			let e = this.properties, t = [...ee(e), ...te(e)];
			for (let n of t) this.createProperty(n, e[n]);
		}
		let e = this[Symbol.metadata];
		if (e !== null) {
			let t = litPropertyMetadata.get(e);
			if (t !== void 0) for (let [e, n] of t) this.elementProperties.set(e, n);
		}
		this._$Eh = /* @__PURE__ */ new Map();
		for (let [e, t] of this.elementProperties) {
			let n = this._$Eu(e, t);
			n !== void 0 && this._$Eh.set(n, e);
		}
		this.elementStyles = this.finalizeStyles(this.styles);
	}
	static finalizeStyles(e) {
		let t = [];
		if (Array.isArray(e)) {
			let n = new Set(e.flat(1 / 0).reverse());
			for (let e of n) t.unshift(c(e));
		} else e !== void 0 && t.push(c(e));
		return t;
	}
	static _$Eu(e, t) {
		let n = t.attribute;
		return !1 === n ? void 0 : typeof n == "string" ? n : typeof e == "string" ? e.toLowerCase() : void 0;
	}
	constructor() {
		super(), this._$Ep = void 0, this.isUpdatePending = !1, this.hasUpdated = !1, this._$Em = null, this._$Ev();
	}
	_$Ev() {
		this._$ES = new Promise((e) => this.enableUpdating = e), this._$AL = /* @__PURE__ */ new Map(), this._$E_(), this.requestUpdate(), this.constructor.l?.forEach((e) => e(this));
	}
	addController(e) {
		(this._$EO ??= /* @__PURE__ */ new Set()).add(e), this.renderRoot !== void 0 && this.isConnected && e.hostConnected?.();
	}
	removeController(e) {
		this._$EO?.delete(e);
	}
	_$E_() {
		let e = /* @__PURE__ */ new Map(), t = this.constructor.elementProperties;
		for (let n of t.keys()) this.hasOwnProperty(n) && (e.set(n, this[n]), delete this[n]);
		e.size > 0 && (this._$Ep = e);
	}
	createRenderRoot() {
		let e = this.shadowRoot ?? this.attachShadow(this.constructor.shadowRootOptions);
		return s(e, this.constructor.elementStyles), e;
	}
	connectedCallback() {
		this.renderRoot ??= this.createRenderRoot(), this.enableUpdating(!0), this._$EO?.forEach((e) => e.hostConnected?.());
	}
	enableUpdating(e) {}
	disconnectedCallback() {
		this._$EO?.forEach((e) => e.hostDisconnected?.());
	}
	attributeChangedCallback(e, t, n) {
		this._$AK(e, n);
	}
	_$ET(e, t) {
		let n = this.constructor.elementProperties.get(e), r = this.constructor._$Eu(e, n);
		if (r !== void 0 && !0 === n.reflect) {
			let i = (n.converter?.toAttribute === void 0 ? h : n.converter).toAttribute(t, n.type);
			this._$Em = e, i == null ? this.removeAttribute(r) : this.setAttribute(r, i), this._$Em = null;
		}
	}
	_$AK(e, t) {
		let n = this.constructor, r = n._$Eh.get(e);
		if (r !== void 0 && this._$Em !== r) {
			let e = n.getPropertyOptions(r), i = typeof e.converter == "function" ? { fromAttribute: e.converter } : e.converter?.fromAttribute === void 0 ? h : e.converter;
			this._$Em = r;
			let a = i.fromAttribute(t, e.type);
			this[r] = a ?? this._$Ej?.get(r) ?? a, this._$Em = null;
		}
	}
	requestUpdate(e, t, n, r = !1, i) {
		if (e !== void 0) {
			let a = this.constructor;
			if (!1 === r && (i = this[e]), n ??= a.getPropertyOptions(e), !((n.hasChanged ?? g)(i, t) || n.useDefault && n.reflect && i === this._$Ej?.get(e) && !this.hasAttribute(a._$Eu(e, n)))) return;
			this.C(e, t, n);
		}
		!1 === this.isUpdatePending && (this._$ES = this._$EP());
	}
	C(e, t, { useDefault: n, reflect: r, wrapped: i }, a) {
		n && !(this._$Ej ??= /* @__PURE__ */ new Map()).has(e) && (this._$Ej.set(e, a ?? t ?? this[e]), !0 !== i || a !== void 0) || (this._$AL.has(e) || (this.hasUpdated || n || (t = void 0), this._$AL.set(e, t)), !0 === r && this._$Em !== e && (this._$Eq ??= /* @__PURE__ */ new Set()).add(e));
	}
	async _$EP() {
		this.isUpdatePending = !0;
		try {
			await this._$ES;
		} catch (e) {
			Promise.reject(e);
		}
		let e = this.scheduleUpdate();
		return e != null && await e, !this.isUpdatePending;
	}
	scheduleUpdate() {
		return this.performUpdate();
	}
	performUpdate() {
		if (!this.isUpdatePending) return;
		if (!this.hasUpdated) {
			if (this.renderRoot ??= this.createRenderRoot(), this._$Ep) {
				for (let [e, t] of this._$Ep) this[e] = t;
				this._$Ep = void 0;
			}
			let e = this.constructor.elementProperties;
			if (e.size > 0) for (let [t, n] of e) {
				let { wrapped: e } = n, r = this[t];
				!0 !== e || this._$AL.has(t) || r === void 0 || this.C(t, void 0, n, r);
			}
		}
		let e = !1, t = this._$AL;
		try {
			e = this.shouldUpdate(t), e ? (this.willUpdate(t), this._$EO?.forEach((e) => e.hostUpdate?.()), this.update(t)) : this._$EM();
		} catch (t) {
			throw e = !1, this._$EM(), t;
		}
		e && this._$AE(t);
	}
	willUpdate(e) {}
	_$AE(e) {
		this._$EO?.forEach((e) => e.hostUpdated?.()), this.hasUpdated || (this.hasUpdated = !0, this.firstUpdated(e)), this.updated(e);
	}
	_$EM() {
		this._$AL = /* @__PURE__ */ new Map(), this.isUpdatePending = !1;
	}
	get updateComplete() {
		return this.getUpdateComplete();
	}
	getUpdateComplete() {
		return this._$ES;
	}
	shouldUpdate(e) {
		return !0;
	}
	update(e) {
		this._$Eq &&= this._$Eq.forEach((e) => this._$ET(e, this[e])), this._$EM();
	}
	updated(e) {}
	firstUpdated(e) {}
};
v.elementStyles = [], v.shadowRootOptions = { mode: "open" }, v[m("elementProperties")] = /* @__PURE__ */ new Map(), v[m("finalized")] = /* @__PURE__ */ new Map(), ie?.({ ReactiveElement: v }), (f.reactiveElementVersions ??= []).push("2.1.2");
// node_modules/lit-html/lit-html.js
var y = globalThis, b = (e) => e, x = y.trustedTypes, S = x ? x.createPolicy("lit-html", { createHTML: (e) => e }) : void 0, C = "$lit$", w = `lit$${Math.random().toFixed(9).slice(2)}$`, T = "?" + w, ae = `<${T}>`, E = document, D = () => E.createComment(""), O = (e) => e === null || typeof e != "object" && typeof e != "function", k = Array.isArray, oe = (e) => k(e) || typeof e?.[Symbol.iterator] == "function", A = "[ 	\n\f\r]", j = /<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g, M = /-->/g, N = />/g, P = RegExp(`>|${A}(?:([^\\s"'>=/]+)(${A}*=${A}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`, "g"), F = /'/g, I = /"/g, L = /^(?:script|style|textarea|title)$/i, R = ((e) => (t, ...n) => ({
	_$litType$: e,
	strings: t,
	values: n
}))(1), z = Symbol.for("lit-noChange"), B = Symbol.for("lit-nothing"), V = /* @__PURE__ */ new WeakMap(), H = E.createTreeWalker(E, 129);
function U(e, t) {
	if (!k(e) || !e.hasOwnProperty("raw")) throw Error("invalid template strings array");
	return S === void 0 ? t : S.createHTML(t);
}
var se = (e, t) => {
	let n = e.length - 1, r = [], i, a = t === 2 ? "<svg>" : t === 3 ? "<math>" : "", o = j;
	for (let t = 0; t < n; t++) {
		let n = e[t], s, c, l = -1, u = 0;
		for (; u < n.length && (o.lastIndex = u, c = o.exec(n), c !== null);) u = o.lastIndex, o === j ? c[1] === "!--" ? o = M : c[1] === void 0 ? c[2] === void 0 ? c[3] !== void 0 && (o = P) : (L.test(c[2]) && (i = RegExp("</" + c[2], "g")), o = P) : o = N : o === P ? c[0] === ">" ? (o = i ?? j, l = -1) : c[1] === void 0 ? l = -2 : (l = o.lastIndex - c[2].length, s = c[1], o = c[3] === void 0 ? P : c[3] === "\"" ? I : F) : o === I || o === F ? o = P : o === M || o === N ? o = j : (o = P, i = void 0);
		let d = o === P && e[t + 1].startsWith("/>") ? " " : "";
		a += o === j ? n + ae : l >= 0 ? (r.push(s), n.slice(0, l) + C + n.slice(l) + w + d) : n + w + (l === -2 ? t : d);
	}
	return [U(e, a + (e[n] || "<?>") + (t === 2 ? "</svg>" : t === 3 ? "</math>" : "")), r];
}, W = class e {
	constructor({ strings: t, _$litType$: n }, r) {
		let i;
		this.parts = [];
		let a = 0, o = 0, s = t.length - 1, c = this.parts, [l, u] = se(t, n);
		if (this.el = e.createElement(l, r), H.currentNode = this.el.content, n === 2 || n === 3) {
			let e = this.el.content.firstChild;
			e.replaceWith(...e.childNodes);
		}
		for (; (i = H.nextNode()) !== null && c.length < s;) {
			if (i.nodeType === 1) {
				if (i.hasAttributes()) for (let e of i.getAttributeNames()) if (e.endsWith(C)) {
					let t = u[o++], n = i.getAttribute(e).split(w), r = /([.?@])?(.*)/.exec(t);
					c.push({
						type: 1,
						index: a,
						name: r[2],
						strings: n,
						ctor: r[1] === "." ? le : r[1] === "?" ? ue : r[1] === "@" ? de : q
					}), i.removeAttribute(e);
				} else e.startsWith(w) && (c.push({
					type: 6,
					index: a
				}), i.removeAttribute(e));
				if (L.test(i.tagName)) {
					let e = i.textContent.split(w), t = e.length - 1;
					if (t > 0) {
						i.textContent = x ? x.emptyScript : "";
						for (let n = 0; n < t; n++) i.append(e[n], D()), H.nextNode(), c.push({
							type: 2,
							index: ++a
						});
						i.append(e[t], D());
					}
				}
			} else if (i.nodeType === 8) {
				if (i.data === T) c.push({
					type: 2,
					index: a
				});
				else {
					let e = -1;
					for (; (e = i.data.indexOf(w, e + 1)) !== -1;) c.push({
						type: 7,
						index: a
					}), e += w.length - 1;
				}
			}
			a++;
		}
	}
	static createElement(e, t) {
		let n = E.createElement("template");
		return n.innerHTML = e, n;
	}
};
function G(e, t, n = e, r) {
	if (t === z) return t;
	let i = r === void 0 ? n._$Cl : n._$Co?.[r], a = O(t) ? void 0 : t._$litDirective$;
	return i?.constructor !== a && (i?._$AO?.(!1), a === void 0 ? i = void 0 : (i = new a(e), i._$AT(e, n, r)), r === void 0 ? n._$Cl = i : (n._$Co ??= [])[r] = i), i !== void 0 && (t = G(e, i._$AS(e, t.values), i, r)), t;
}
var ce = class {
	constructor(e, t) {
		this._$AV = [], this._$AN = void 0, this._$AD = e, this._$AM = t;
	}
	get parentNode() {
		return this._$AM.parentNode;
	}
	get _$AU() {
		return this._$AM._$AU;
	}
	u(e) {
		let { el: { content: t }, parts: n } = this._$AD, r = (e?.creationScope ?? E).importNode(t, !0);
		H.currentNode = r;
		let i = H.nextNode(), a = 0, o = 0, s = n[0];
		for (; s !== void 0;) {
			if (a === s.index) {
				let t;
				s.type === 2 ? t = new K(i, i.nextSibling, this, e) : s.type === 1 ? t = new s.ctor(i, s.name, s.strings, this, e) : s.type === 6 && (t = new fe(i, this, e)), this._$AV.push(t), s = n[++o];
			}
			a !== s?.index && (i = H.nextNode(), a++);
		}
		return H.currentNode = E, r;
	}
	p(e) {
		let t = 0;
		for (let n of this._$AV) n !== void 0 && (n.strings === void 0 ? n._$AI(e[t]) : (n._$AI(e, n, t), t += n.strings.length - 2)), t++;
	}
}, K = class e {
	get _$AU() {
		return this._$AM?._$AU ?? this._$Cv;
	}
	constructor(e, t, n, r) {
		this.type = 2, this._$AH = B, this._$AN = void 0, this._$AA = e, this._$AB = t, this._$AM = n, this.options = r, this._$Cv = r?.isConnected ?? !0;
	}
	get parentNode() {
		let e = this._$AA.parentNode, t = this._$AM;
		return t !== void 0 && e?.nodeType === 11 && (e = t.parentNode), e;
	}
	get startNode() {
		return this._$AA;
	}
	get endNode() {
		return this._$AB;
	}
	_$AI(e, t = this) {
		e = G(this, e, t), O(e) ? e === B || e == null || e === "" ? (this._$AH !== B && this._$AR(), this._$AH = B) : e !== this._$AH && e !== z && this._(e) : e._$litType$ === void 0 ? e.nodeType === void 0 ? oe(e) ? this.k(e) : this._(e) : this.T(e) : this.$(e);
	}
	O(e) {
		return this._$AA.parentNode.insertBefore(e, this._$AB);
	}
	T(e) {
		this._$AH !== e && (this._$AR(), this._$AH = this.O(e));
	}
	_(e) {
		this._$AH !== B && O(this._$AH) ? this._$AA.nextSibling.data = e : this.T(E.createTextNode(e)), this._$AH = e;
	}
	$(e) {
		let { values: t, _$litType$: n } = e, r = typeof n == "number" ? this._$AC(e) : (n.el === void 0 && (n.el = W.createElement(U(n.h, n.h[0]), this.options)), n);
		if (this._$AH?._$AD === r) this._$AH.p(t);
		else {
			let e = new ce(r, this), n = e.u(this.options);
			e.p(t), this.T(n), this._$AH = e;
		}
	}
	_$AC(e) {
		let t = V.get(e.strings);
		return t === void 0 && V.set(e.strings, t = new W(e)), t;
	}
	k(t) {
		k(this._$AH) || (this._$AH = [], this._$AR());
		let n = this._$AH, r, i = 0;
		for (let a of t) i === n.length ? n.push(r = new e(this.O(D()), this.O(D()), this, this.options)) : r = n[i], r._$AI(a), i++;
		i < n.length && (this._$AR(r && r._$AB.nextSibling, i), n.length = i);
	}
	_$AR(e = this._$AA.nextSibling, t) {
		for (this._$AP?.(!1, !0, t); e !== this._$AB;) {
			let t = b(e).nextSibling;
			b(e).remove(), e = t;
		}
	}
	setConnected(e) {
		this._$AM === void 0 && (this._$Cv = e, this._$AP?.(e));
	}
}, q = class {
	get tagName() {
		return this.element.tagName;
	}
	get _$AU() {
		return this._$AM._$AU;
	}
	constructor(e, t, n, r, i) {
		this.type = 1, this._$AH = B, this._$AN = void 0, this.element = e, this.name = t, this._$AM = r, this.options = i, n.length > 2 || n[0] !== "" || n[1] !== "" ? (this._$AH = Array(n.length - 1).fill(/* @__PURE__ */ new String()), this.strings = n) : this._$AH = B;
	}
	_$AI(e, t = this, n, r) {
		let i = this.strings, a = !1;
		if (i === void 0) e = G(this, e, t, 0), a = !O(e) || e !== this._$AH && e !== z, a && (this._$AH = e);
		else {
			let r = e, o, s;
			for (e = i[0], o = 0; o < i.length - 1; o++) s = G(this, r[n + o], t, o), s === z && (s = this._$AH[o]), a ||= !O(s) || s !== this._$AH[o], s === B ? e = B : e !== B && (e += (s ?? "") + i[o + 1]), this._$AH[o] = s;
		}
		a && !r && this.j(e);
	}
	j(e) {
		e === B ? this.element.removeAttribute(this.name) : this.element.setAttribute(this.name, e ?? "");
	}
}, le = class extends q {
	constructor() {
		super(...arguments), this.type = 3;
	}
	j(e) {
		this.element[this.name] = e === B ? void 0 : e;
	}
}, ue = class extends q {
	constructor() {
		super(...arguments), this.type = 4;
	}
	j(e) {
		this.element.toggleAttribute(this.name, !!e && e !== B);
	}
}, de = class extends q {
	constructor(e, t, n, r, i) {
		super(e, t, n, r, i), this.type = 5;
	}
	_$AI(e, t = this) {
		if ((e = G(this, e, t, 0) ?? B) === z) return;
		let n = this._$AH, r = e === B && n !== B || e.capture !== n.capture || e.once !== n.once || e.passive !== n.passive, i = e !== B && (n === B || r);
		r && this.element.removeEventListener(this.name, this, n), i && this.element.addEventListener(this.name, this, e), this._$AH = e;
	}
	handleEvent(e) {
		typeof this._$AH == "function" ? this._$AH.call(this.options?.host ?? this.element, e) : this._$AH.handleEvent(e);
	}
}, fe = class {
	constructor(e, t, n) {
		this.element = e, this.type = 6, this._$AN = void 0, this._$AM = t, this.options = n;
	}
	get _$AU() {
		return this._$AM._$AU;
	}
	_$AI(e) {
		G(this, e);
	}
}, pe = y.litHtmlPolyfillSupport;
pe?.(W, K), (y.litHtmlVersions ??= []).push("3.3.3");
var me = (e, t, n) => {
	let r = n?.renderBefore ?? t, i = r._$litPart$;
	if (i === void 0) {
		let e = n?.renderBefore ?? null;
		r._$litPart$ = i = new K(t.insertBefore(D(), e), e, void 0, n ?? {});
	}
	return i._$AI(e), i;
}, J = globalThis, Y = class extends v {
	constructor() {
		super(...arguments), this.renderOptions = { host: this }, this._$Do = void 0;
	}
	createRenderRoot() {
		let e = super.createRenderRoot();
		return this.renderOptions.renderBefore ??= e.firstChild, e;
	}
	update(e) {
		let t = this.render();
		this.hasUpdated || (this.renderOptions.isConnected = this.isConnected), super.update(e), this._$Do = me(t, this.renderRoot, this.renderOptions);
	}
	connectedCallback() {
		super.connectedCallback(), this._$Do?.setConnected(!0);
	}
	disconnectedCallback() {
		super.disconnectedCallback(), this._$Do?.setConnected(!1);
	}
	render() {
		return z;
	}
};
Y._$litElement$ = !0, Y.finalized = !0, J.litElementHydrateSupport?.({ LitElement: Y });
var he = J.litElementPolyfillSupport;
he?.({ LitElement: Y }), (J.litElementVersions ??= []).push("4.2.2");
var X = {
	title: "Batteries",
	cards: "Cards",
	table: "Table",
	filters: "Filters",
	lowOnly: "Low batteries only",
	search: "Search",
	close: "Close",
	details: "Details",
	room: "Room",
	device: "Device",
	unplaced: "No room",
	unassigned: "Sources awaiting assignment",
	unlinked: "Unlinked source",
	status: "Status",
	availability: "Availability",
	reading: "Battery sources",
	summary: "On this page",
	countOne: "{count} visible item",
	countOther: "{count} visible items",
	home: "Home Assistant home",
	empty: "No batteries match these filters.",
	loading: "Loading batteries…",
	offline: "Battery inventory is unavailable.",
	loadError: "Could not connect to the battery inventory.",
	saveError: "Could not save this assignment.",
	normal: "Normal",
	low: "Low",
	critical: "Critical",
	unknown: "Unknown",
	unavailable: "Unavailable",
	complete: "Complete",
	partial: "Partial data",
	no_data: "No data",
	binary: "Battery-low indicator",
	percent: "Battery level",
	assignment: "Battery set name",
	assignHelp: "Use the same name for sources that measure the same physical set.",
	save: "Save",
	reset: "Automatic assignment",
	previous: "Previous page",
	next: "Next page",
	toggleSort: "Change device name sort order"
}, Z = {
	en: X,
	es: {
		title: "Baterías",
		cards: "Tarjetas",
		table: "Tabla",
		filters: "Filtros",
		lowOnly: "Solo baterías bajas",
		search: "Buscar",
		close: "Cerrar",
		details: "Detalles",
		room: "Habitación",
		device: "Dispositivo",
		unplaced: "Sin habitación",
		unassigned: "Fuentes pendientes de asignar",
		unlinked: "Fuente sin dispositivo",
		status: "Estado",
		availability: "Disponibilidad",
		reading: "Fuentes de batería",
		summary: "En esta página",
		countOne: "{count} elemento visible",
		countOther: "{count} elementos visibles",
		home: "Inicio de Home Assistant",
		empty: "Ninguna batería coincide con estos filtros.",
		loading: "Cargando baterías…",
		offline: "El inventario de baterías no está disponible.",
		loadError: "No se pudo conectar al inventario de baterías.",
		saveError: "No se pudo guardar la asignación.",
		normal: "Normal",
		low: "Baja",
		critical: "Crítica",
		unknown: "Desconocido",
		unavailable: "No disponible",
		complete: "Completa",
		partial: "Datos parciales",
		no_data: "Sin datos",
		binary: "Indicador de batería baja",
		percent: "Nivel de batería",
		assignment: "Nombre del conjunto de baterías",
		assignHelp: "Usa el mismo nombre para las fuentes que miden el mismo conjunto físico.",
		save: "Guardar",
		reset: "Asignación automática",
		previous: "Página anterior",
		next: "Página siguiente",
		toggleSort: "Cambiar el orden por nombre del dispositivo"
	}
}, Q = "device_battery_manager", ge = 100, $ = (e) => e.device_id ?? e.unassigned[0]?.id ?? "", _e = class extends Y {
	static properties = {
		hass: { attribute: !1 },
		narrow: { type: Boolean },
		snapshot: { state: !0 },
		failed: { state: !0 },
		view: { state: !0 },
		lowOnly: { state: !0 },
		search: { state: !0 },
		descending: { state: !0 },
		offset: { state: !0 },
		selected: { state: !0 },
		saving: { state: !0 },
		saveFailed: { state: !0 }
	};
	static styles = o`
    :host {
      display: block;
      color: var(--primary-text-color, #202124);
      background: var(--primary-background-color, #fff);
      min-block-size: 100%;
      color-scheme: light dark;
    }
    main { padding: clamp(1rem, 3vw, 2rem); max-inline-size: 90rem; margin-inline: auto; }
    a { color: inherit; display: inline-flex; min-block-size: 2.75rem; align-items: center; }
    h1 { margin-block: 0 1rem; font-size: clamp(1.6rem, 3vw, 2.2rem); }
    h2 { font-size: 1.15rem; }
    button, input {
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
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(16rem, 100%), 1fr)); gap: .75rem; }
    .card { text-align: start; padding: 1rem; display: grid; gap: .4rem; overflow-wrap: anywhere; }
    .table { overflow-x: auto; }
    table { border-collapse: collapse; inline-size: 100%; }
    th, td { padding: .55rem; text-align: start; border-block-end: 1px solid var(--divider-color, GrayText); }
    .pagination { margin-block-start: 1.25rem; }
    dialog {
      border: 1px solid var(--divider-color, GrayText); border-radius: 1rem;
      padding: 1rem; color: inherit; background: var(--card-background-color, Canvas);
      inline-size: min(32rem, calc(100% - 3rem)); max-block-size: 80vh;
    }
    dialog::backdrop { background: rgb(0 0 0 / .55); }
    label { display: grid; gap: .35rem; margin-block: .65rem; }
    label.checkbox { display: flex; align-items: center; }
    input[type="checkbox"] { min-block-size: 1.25rem; min-inline-size: 1.25rem; }
    fieldset { margin-block: .8rem; border: 1px solid var(--divider-color, GrayText); border-radius: .55rem; }
    legend { overflow-wrap: anywhere; }
  `;
	connection;
	generation = 0;
	unsubscribe;
	constructor() {
		super(), this.narrow = !1, this.view = "cards", this.lowOnly = !1, this.search = "", this.descending = !1, this.offset = 0, this.selected = "", this.failed = !1, this.saving = !1, this.saveFailed = !1;
	}
	connectedCallback() {
		super.connectedCallback(), this.hass && this.subscribe();
	}
	disconnectedCallback() {
		super.disconnectedCallback(), this.stop(), this.connection = void 0;
	}
	shouldUpdate(e) {
		if (e.size !== 1 || !e.has("hass")) return !0;
		let t = e.get("hass");
		return t?.connection !== this.hass?.connection || (t?.locale?.language || t?.language) !== this.locale || t?.user?.is_admin !== this.hass?.user?.is_admin;
	}
	updated() {
		this.hass && this.connection !== this.hass.connection && this.subscribe();
	}
	stop() {
		this.generation++, this.unsubscribe && this.unsubscribe().catch(() => void 0), this.unsubscribe = void 0;
	}
	subscribe() {
		if (!this.hass || !this.isConnected) return;
		this.stop(), this.connection = this.hass.connection;
		let e = this.generation;
		this.failed = !1, this.connection.subscribeMessage((t) => {
			e === this.generation && (this.snapshot = t, t.available && !t.items.length && this.offset > 0 && this.go(-100));
		}, {
			type: `${Q}/subscribe_inventory`,
			offset: this.offset,
			limit: ge
		}).then((t) => {
			e === this.generation ? this.unsubscribe = t : t().catch(() => void 0);
		}).catch(() => {
			e === this.generation && (this.failed = !0);
		});
	}
	go(e) {
		this.offset = Math.max(0, this.offset + e), this.snapshot = void 0, this.subscribe();
	}
	get locale() {
		return this.hass?.locale?.language || this.hass?.language || "en";
	}
	t(e) {
		return (Z[this.locale] ?? Z[this.locale.split("-")[0]] ?? X)[e];
	}
	itemTitle(e) {
		return e.name || e.unassigned[0]?.name || e.unassigned[0]?.entity_id || this.t("device");
	}
	area(e) {
		return e.area?.name ?? this.t("unplaced");
	}
	sourceName(e) {
		return e.name || e.entity_id;
	}
	isLow(e) {
		let t = (e) => e === "low" || e === "critical";
		return e.sets.some((e) => t(e.status)) || e.unassigned.some((e) => t(e.status));
	}
	describe(e) {
		return [...e.sets.map((e) => {
			let t = e.sources.filter((e) => e.percent !== null), n = new Intl.NumberFormat(this.locale, {
				style: "percent",
				maximumFractionDigits: 1
			}), r = t.length === 1 ? t[0].percent : null;
			return [
				r === null ? null : n.format(r / 100),
				this.t(e.status),
				e.availability === "complete" ? null : this.t(e.availability)
			].filter((e) => e !== null).join(" · ");
		}), ...e.unassigned.length ? [this.t("unassigned")] : []].join(" · ");
	}
	showDialog(e) {
		this.renderRoot.querySelector(`#${e}`)?.showModal();
	}
	async openDetails(e) {
		this.selected = $(e), this.saveFailed = !1, await this.updateComplete, this.showDialog("details");
	}
	async assign(e, t) {
		this.saving = !0, this.saveFailed = !1;
		try {
			await this.hass?.callWS({
				type: `${Q}/assign_source`,
				source_id: e.id,
				assignment: t
			});
		} catch {
			this.saveFailed = !0;
		} finally {
			this.saving = !1;
		}
	}
	renderSource(e, t, n) {
		let r = new Intl.NumberFormat(this.locale, {
			style: "percent",
			maximumFractionDigits: 1
		});
		return R`
      <fieldset>
        <legend>${this.sourceName(e)}</legend>
        <p>${this.t(e.kind)} · ${this.t(e.status)}
          ${e.percent === null ? B : r.format(e.percent / 100)}</p>
        ${this.hass?.user?.is_admin && t.device_id ? R`
          <form @submit=${(t) => {
			t.preventDefault();
			let n = new FormData(t.currentTarget).get("assignment");
			typeof n == "string" && n.trim() && this.assign(e, n.trim());
		}}>
            <label>${this.t("assignment")}
              <input name="assignment" maxlength="48" required .value=${n ?? ""}
                aria-describedby="assignment-help">
            </label>
            <div class="controls">
              <button type="submit" ?disabled=${this.saving}>${this.t("save")}</button>
              ${n ? R`<button type="button" ?disabled=${this.saving}
                @click=${() => void this.assign(e, null)}>${this.t("reset")}</button>` : B}
            </div>
          </form>` : B}
      </fieldset>
    `;
	}
	render() {
		let e = /^(ar|fa|he|ur|yi|ps|sd)(-|$)/i.test(this.locale), t = this.snapshot?.items ?? [], n = this.search.trim().toLocaleLowerCase(this.locale), r = new Intl.Collator(this.locale, { numeric: !0 }), i = t.filter((e) => (!this.lowOnly || this.isLow(e)) && (!n || `${this.itemTitle(e)} ${this.area(e)}`.toLocaleLowerCase(this.locale).includes(n))).sort((e, t) => (this.descending ? -1 : 1) * r.compare(this.itemTitle(e), this.itemTitle(t))), a = /* @__PURE__ */ new Map();
		for (let e of i) {
			let t = this.area(e), n = a.get(t);
			n ? n.push(e) : a.set(t, [e]);
		}
		let o = t.find((e) => $(e) === this.selected), s = new Intl.NumberFormat(this.locale).format(i.length), c = new Intl.PluralRules(this.locale).select(i.length), l = this.t(c === "one" ? "countOne" : "countOther").replace("{count}", s);
		return R`
      <main lang=${this.locale} dir=${e ? "rtl" : "ltr"}>
        ${this.narrow ? R`<a href="/">${this.t("home")}</a>` : B}
        <h1>${this.t("title")}</h1>
        <div class="controls">
          <button aria-pressed=${this.view === "cards"} @click=${() => this.view = "cards"}>${this.t("cards")}</button>
          <button aria-pressed=${this.view === "table"} @click=${() => this.view = "table"}>${this.t("table")}</button>
          <button aria-pressed=${this.lowOnly} @click=${() => this.lowOnly = !this.lowOnly}>${this.t("lowOnly")}</button>
          <button aria-haspopup="dialog" @click=${() => this.showDialog("filters")}>${this.t("filters")}</button>
        </div>
        <p role="status" class="summary">${this.failed ? this.t("loadError") : this.snapshot ? this.snapshot.available ? i.length ? `${this.t("summary")} · ${l}` : this.t("empty") : this.t("offline") : this.t("loading")}</p>
        ${this.view === "cards" ? [...a].map(([e, t]) => R`
          <section><h2>${e}</h2><div class="grid">${t.map((e) => R`
            <button class="card" aria-haspopup="dialog" @click=${() => void this.openDetails(e)}>
              <strong>${this.itemTitle(e)}</strong><span>${this.describe(e)}</span>
            </button>`)}</div></section>`) : i.length ? R`
          <div class="table"><table>
            <thead><tr>
              <th scope="col" aria-sort=${this.descending ? "descending" : "ascending"}>
                <button aria-label=${this.t("toggleSort")}
                  @click=${() => this.descending = !this.descending}>${this.t("device")}</button>
              </th><th scope="col">${this.t("room")}</th><th scope="col">${this.t("status")}</th>
            </tr></thead>
            <tbody>${i.map((e) => R`<tr>
              <th scope="row"><button aria-haspopup="dialog" @click=${() => void this.openDetails(e)}>
                ${this.itemTitle(e)}</button></th><td>${this.area(e)}</td><td>${this.describe(e)}</td>
            </tr>`)}</tbody>
          </table></div>` : B}
        ${this.offset || this.snapshot?.next_offset != null ? R`
          <nav class="controls pagination" aria-label=${this.t("summary")}>
            <button ?disabled=${this.offset === 0} @click=${() => this.go(-100)}>${this.t("previous")}</button>
            <button ?disabled=${this.snapshot?.next_offset == null} @click=${() => this.go(ge)}>${this.t("next")}</button>
          </nav>` : B}
        <dialog id="filters" aria-labelledby="filter-title">
          <h2 id="filter-title">${this.t("filters")}</h2>
          <label>${this.t("search")}<input type="search" .value=${this.search}
            @input=${(e) => this.search = e.target.value}></label>
          <label class="checkbox"><input type="checkbox" .checked=${this.lowOnly}
            @change=${(e) => this.lowOnly = e.target.checked}>${this.t("lowOnly")}</label>
          <form method="dialog"><button>${this.t("close")}</button></form>
        </dialog>
        <dialog id="details" aria-labelledby="device-title">
          <h2 id="device-title">${o ? this.itemTitle(o) : this.t("details")}</h2>
          ${o ? R`
            ${this.hass?.user?.is_admin && o.device_id ? R`<p id="assignment-help">${this.t("assignHelp")}</p>` : B}
            ${o.sets.map((e) => e.sources.map((t) => this.renderSource(t, o, e.assignment_id)))}
            ${o.unassigned.length ? R`<h3>${this.t("unassigned")}</h3>
              ${o.unassigned.map((e) => this.renderSource(e, o, null))}` : B}
          ` : B}
          ${this.saveFailed ? R`<p role="alert">${this.t("saveError")}</p>` : B}
          <form method="dialog"><button>${this.t("close")}</button></form>
        </dialog>
      </main>`;
	}
};
customElements.get("device-battery-manager-panel") || customElements.define("device-battery-manager-panel", _e);
