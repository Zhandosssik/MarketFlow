--
-- PostgreSQL database dump
--

\restrict bvPtzz11a8xMZzlgHfq4IYyrC8vH2vsoN1BpFUPrq9rJ7wJEIpjtl5pFBUZQv1R

-- Dumped from database version 18.1
-- Dumped by pg_dump version 18.1

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: arrivals; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.arrivals (
    id integer NOT NULL,
    arrival_date date,
    store character varying(100),
    supplier_id integer,
    invoice_number character varying(50),
    currency character varying(10),
    comment text
);


ALTER TABLE public.arrivals OWNER TO postgres;

--
-- Name: arrivals_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.arrivals_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.arrivals_id_seq OWNER TO postgres;

--
-- Name: arrivals_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.arrivals_id_seq OWNED BY public.arrivals.id;


--
-- Name: banned_goods; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.banned_goods (
    id integer NOT NULL,
    product_id integer,
    reason text,
    date_added date DEFAULT CURRENT_DATE
);


ALTER TABLE public.banned_goods OWNER TO postgres;

--
-- Name: banned_goods_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.banned_goods_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.banned_goods_id_seq OWNER TO postgres;

--
-- Name: banned_goods_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.banned_goods_id_seq OWNED BY public.banned_goods.id;


--
-- Name: banned_items; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.banned_items (
    id integer NOT NULL,
    item_id integer,
    reason text,
    banned_by character varying(255),
    date_banned date DEFAULT CURRENT_DATE
);


ALTER TABLE public.banned_items OWNER TO postgres;

--
-- Name: banned_items_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.banned_items_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.banned_items_id_seq OWNER TO postgres;

--
-- Name: banned_items_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.banned_items_id_seq OWNED BY public.banned_items.id;


--
-- Name: business_info; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.business_info (
    id integer NOT NULL,
    business_name character varying(255),
    niche character varying(100),
    email character varying(100),
    outlets_count integer,
    warehouses_count integer,
    setup_date timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);


ALTER TABLE public.business_info OWNER TO postgres;

--
-- Name: business_info_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.business_info_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.business_info_id_seq OWNER TO postgres;

--
-- Name: business_info_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.business_info_id_seq OWNED BY public.business_info.id;


--
-- Name: currency_rates; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.currency_rates (
    code character varying(5) NOT NULL,
    name character varying(50),
    rate numeric(10,2),
    diff numeric(10,2),
    last_updated timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);


ALTER TABLE public.currency_rates OWNER TO postgres;

--
-- Name: discounts; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.discounts (
    id integer NOT NULL,
    name character varying(200),
    type character varying(20),
    value numeric(10,2),
    min_sum numeric(15,2),
    description text,
    is_active boolean DEFAULT true
);


ALTER TABLE public.discounts OWNER TO postgres;

--
-- Name: discounts_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.discounts_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.discounts_id_seq OWNER TO postgres;

--
-- Name: discounts_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.discounts_id_seq OWNED BY public.discounts.id;


--
-- Name: employees; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.employees (
    id integer NOT NULL,
    first_name character varying(100),
    last_name character varying(100),
    "position" character varying(100),
    username character varying(50),
    password character varying(100),
    is_active boolean DEFAULT true
);


ALTER TABLE public.employees OWNER TO postgres;

--
-- Name: employees_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.employees_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.employees_id_seq OWNER TO postgres;

--
-- Name: employees_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.employees_id_seq OWNED BY public.employees.id;


--
-- Name: expenses; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.expenses (
    id integer NOT NULL,
    category character varying(100),
    amount numeric(15,2),
    location_id integer,
    date_added date DEFAULT CURRENT_DATE,
    comment text,
    product_id integer,
    qty numeric(10,2)
);


ALTER TABLE public.expenses OWNER TO postgres;

--
-- Name: expenses_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.expenses_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.expenses_id_seq OWNER TO postgres;

--
-- Name: expenses_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.expenses_id_seq OWNED BY public.expenses.id;


--
-- Name: financial_docs; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.financial_docs (
    id integer NOT NULL,
    doc_type character varying(20),
    category character varying(100),
    amount numeric(15,2),
    description text,
    date_created timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);


ALTER TABLE public.financial_docs OWNER TO postgres;

--
-- Name: financial_docs_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.financial_docs_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.financial_docs_id_seq OWNER TO postgres;

--
-- Name: financial_docs_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.financial_docs_id_seq OWNED BY public.financial_docs.id;


--
-- Name: incoming_docs; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.incoming_docs (
    id integer NOT NULL,
    supplier_name character varying(255),
    doc_date date DEFAULT CURRENT_DATE,
    doc_number character varying(50),
    total_amount numeric(15,2) DEFAULT 0,
    location_id integer,
    note text,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);


ALTER TABLE public.incoming_docs OWNER TO postgres;

--
-- Name: incoming_docs_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.incoming_docs_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.incoming_docs_id_seq OWNER TO postgres;

--
-- Name: incoming_docs_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.incoming_docs_id_seq OWNED BY public.incoming_docs.id;


--
-- Name: incoming_items; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.incoming_items (
    id integer NOT NULL,
    doc_id integer,
    product_id integer,
    name character varying(255),
    article character varying(100),
    barcode character varying(50),
    quantity numeric(10,2),
    price_in numeric(10,2),
    sum_total numeric(15,2)
);


ALTER TABLE public.incoming_items OWNER TO postgres;

--
-- Name: incoming_items_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.incoming_items_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.incoming_items_id_seq OWNER TO postgres;

--
-- Name: incoming_items_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.incoming_items_id_seq OWNED BY public.incoming_items.id;


--
-- Name: inventory; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.inventory (
    id integer NOT NULL,
    name character varying(255),
    article character varying(100),
    barcode character varying(100),
    qty numeric(10,2) DEFAULT 0,
    price_in numeric(10,2),
    price_out numeric(10,2),
    location_id integer
);


ALTER TABLE public.inventory OWNER TO postgres;

--
-- Name: inventory_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.inventory_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.inventory_id_seq OWNER TO postgres;

--
-- Name: inventory_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.inventory_id_seq OWNED BY public.inventory.id;


--
-- Name: locations; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.locations (
    id integer NOT NULL,
    name character varying(100),
    type character varying(50)
);


ALTER TABLE public.locations OWNER TO postgres;

--
-- Name: locations_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.locations_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.locations_id_seq OWNER TO postgres;

--
-- Name: locations_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.locations_id_seq OWNED BY public.locations.id;


--
-- Name: manufacturers; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.manufacturers (
    id integer NOT NULL,
    name character varying(255) NOT NULL,
    country character varying(255),
    description text
);


ALTER TABLE public.manufacturers OWNER TO postgres;

--
-- Name: manufacturers_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.manufacturers_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.manufacturers_id_seq OWNER TO postgres;

--
-- Name: manufacturers_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.manufacturers_id_seq OWNED BY public.manufacturers.id;


--
-- Name: promotion_products; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.promotion_products (
    id integer NOT NULL,
    promotion_id integer,
    product_id integer
);


ALTER TABLE public.promotion_products OWNER TO postgres;

--
-- Name: promotion_products_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.promotion_products_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.promotion_products_id_seq OWNER TO postgres;

--
-- Name: promotion_products_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.promotion_products_id_seq OWNED BY public.promotion_products.id;


--
-- Name: promotions; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.promotions (
    id integer NOT NULL,
    name character varying(200),
    start_date date,
    end_date date,
    discount_percent integer,
    description text,
    is_active boolean DEFAULT true
);


ALTER TABLE public.promotions OWNER TO postgres;

--
-- Name: promotions_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.promotions_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.promotions_id_seq OWNER TO postgres;

--
-- Name: promotions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.promotions_id_seq OWNED BY public.promotions.id;


--
-- Name: sale_items; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.sale_items (
    id integer NOT NULL,
    sale_id integer,
    product_name character varying(255),
    barcode character varying(100),
    qty numeric(10,2),
    price numeric(10,2),
    total numeric(10,2)
);


ALTER TABLE public.sale_items OWNER TO postgres;

--
-- Name: sale_items_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.sale_items_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.sale_items_id_seq OWNER TO postgres;

--
-- Name: sale_items_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.sale_items_id_seq OWNED BY public.sale_items.id;


--
-- Name: sales; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.sales (
    id integer NOT NULL,
    doc_number character varying(50),
    date_created timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    total_sum numeric(15,2),
    payment_type character varying(50),
    cashier_name character varying(100),
    location_id integer
);


ALTER TABLE public.sales OWNER TO postgres;

--
-- Name: sales_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.sales_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.sales_id_seq OWNER TO postgres;

--
-- Name: sales_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.sales_id_seq OWNED BY public.sales.id;


--
-- Name: supplier_returns; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.supplier_returns (
    id integer NOT NULL,
    item_id integer,
    quantity numeric(10,2),
    reason character varying(255),
    date_created date DEFAULT CURRENT_DATE
);


ALTER TABLE public.supplier_returns OWNER TO postgres;

--
-- Name: supplier_returns_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.supplier_returns_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.supplier_returns_id_seq OWNER TO postgres;

--
-- Name: supplier_returns_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.supplier_returns_id_seq OWNED BY public.supplier_returns.id;


--
-- Name: suppliers; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.suppliers (
    id integer NOT NULL,
    name character varying(255) NOT NULL,
    city character varying(100),
    address text,
    phone character varying(50),
    email character varying(100),
    region character varying(100),
    is_supplier boolean DEFAULT true,
    comment text
);


ALTER TABLE public.suppliers OWNER TO postgres;

--
-- Name: suppliers_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.suppliers_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.suppliers_id_seq OWNER TO postgres;

--
-- Name: suppliers_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.suppliers_id_seq OWNED BY public.suppliers.id;


--
-- Name: write_offs; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.write_offs (
    id integer NOT NULL,
    item_id integer,
    quantity integer,
    reason character varying(255),
    date_created date DEFAULT CURRENT_DATE
);


ALTER TABLE public.write_offs OWNER TO postgres;

--
-- Name: write_offs_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.write_offs_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.write_offs_id_seq OWNER TO postgres;

--
-- Name: write_offs_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.write_offs_id_seq OWNED BY public.write_offs.id;


--
-- Name: arrivals id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.arrivals ALTER COLUMN id SET DEFAULT nextval('public.arrivals_id_seq'::regclass);


--
-- Name: banned_goods id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.banned_goods ALTER COLUMN id SET DEFAULT nextval('public.banned_goods_id_seq'::regclass);


--
-- Name: banned_items id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.banned_items ALTER COLUMN id SET DEFAULT nextval('public.banned_items_id_seq'::regclass);


--
-- Name: business_info id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.business_info ALTER COLUMN id SET DEFAULT nextval('public.business_info_id_seq'::regclass);


--
-- Name: discounts id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.discounts ALTER COLUMN id SET DEFAULT nextval('public.discounts_id_seq'::regclass);


--
-- Name: employees id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.employees ALTER COLUMN id SET DEFAULT nextval('public.employees_id_seq'::regclass);


--
-- Name: expenses id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.expenses ALTER COLUMN id SET DEFAULT nextval('public.expenses_id_seq'::regclass);


--
-- Name: financial_docs id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.financial_docs ALTER COLUMN id SET DEFAULT nextval('public.financial_docs_id_seq'::regclass);


--
-- Name: incoming_docs id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.incoming_docs ALTER COLUMN id SET DEFAULT nextval('public.incoming_docs_id_seq'::regclass);


--
-- Name: incoming_items id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.incoming_items ALTER COLUMN id SET DEFAULT nextval('public.incoming_items_id_seq'::regclass);


--
-- Name: inventory id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.inventory ALTER COLUMN id SET DEFAULT nextval('public.inventory_id_seq'::regclass);


--
-- Name: locations id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.locations ALTER COLUMN id SET DEFAULT nextval('public.locations_id_seq'::regclass);


--
-- Name: manufacturers id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.manufacturers ALTER COLUMN id SET DEFAULT nextval('public.manufacturers_id_seq'::regclass);


--
-- Name: promotion_products id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.promotion_products ALTER COLUMN id SET DEFAULT nextval('public.promotion_products_id_seq'::regclass);


--
-- Name: promotions id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.promotions ALTER COLUMN id SET DEFAULT nextval('public.promotions_id_seq'::regclass);


--
-- Name: sale_items id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.sale_items ALTER COLUMN id SET DEFAULT nextval('public.sale_items_id_seq'::regclass);


--
-- Name: sales id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.sales ALTER COLUMN id SET DEFAULT nextval('public.sales_id_seq'::regclass);


--
-- Name: supplier_returns id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.supplier_returns ALTER COLUMN id SET DEFAULT nextval('public.supplier_returns_id_seq'::regclass);


--
-- Name: suppliers id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.suppliers ALTER COLUMN id SET DEFAULT nextval('public.suppliers_id_seq'::regclass);


--
-- Name: write_offs id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.write_offs ALTER COLUMN id SET DEFAULT nextval('public.write_offs_id_seq'::regclass);


--
-- Data for Name: arrivals; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.arrivals (id, arrival_date, store, supplier_id, invoice_number, currency, comment) FROM stdin;
\.


--
-- Data for Name: banned_goods; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.banned_goods (id, product_id, reason, date_added) FROM stdin;
\.


--
-- Data for Name: banned_items; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.banned_items (id, item_id, reason, banned_by, date_banned) FROM stdin;
1	1	Снято с производства	Администратор	2025-12-13
\.


--
-- Data for Name: business_info; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.business_info (id, business_name, niche, email, outlets_count, warehouses_count, setup_date) FROM stdin;
1	Бексултан жане Жандос	Азық-түлік дүкені	jandosturlybek@gmail.com	4	1	2025-12-18 22:06:25.49608
\.


--
-- Data for Name: currency_rates; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.currency_rates (code, name, rate, diff, last_updated) FROM stdin;
USD	АҚШ Доллары	475.50	2.30	2025-12-18 22:05:56.043026
EUR	Евро	515.30	-3.10	2025-12-18 22:05:56.043696
RUB	Ресей рублі	5.15	-0.03	2025-12-18 22:05:56.04403
CNY	Қытай юаны	65.80	0.30	2025-12-18 22:05:56.044361
\.


--
-- Data for Name: discounts; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.discounts (id, name, type, value, min_sum, description, is_active) FROM stdin;
\.


--
-- Data for Name: employees; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.employees (id, first_name, last_name, "position", username, password, is_active) FROM stdin;
1	Басты	Админ	Администратор	zhandos	1234	t
2	Бексултан	Куат	Кассир	beksh	1234	t
\.


--
-- Data for Name: expenses; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.expenses (id, category, amount, location_id, date_added, comment, product_id, qty) FROM stdin;
\.


--
-- Data for Name: financial_docs; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.financial_docs (id, doc_type, category, amount, description, date_created) FROM stdin;
\.


--
-- Data for Name: incoming_docs; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.incoming_docs (id, supplier_name, doc_date, doc_number, total_amount, location_id, note, created_at) FROM stdin;
1	Жандос	2025-12-19	\N	0.00	1	\N	2025-12-19 00:26:38.800264
2	0	2025-12-19	Б/Н	10000000.00	1	1 орнына кіріс	2025-12-19 00:27:01.085078
\.


--
-- Data for Name: incoming_items; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.incoming_items (id, doc_id, product_id, name, article, barcode, quantity, price_in, sum_total) FROM stdin;
1	2	1	Телефон 		082150618174	20.00	500000.00	10000000.00
\.


--
-- Data for Name: inventory; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.inventory (id, name, article, barcode, qty, price_in, price_out, location_id) FROM stdin;
1	Телефон 		082150618174	20.00	500000.00	750000.00	1
\.


--
-- Data for Name: locations; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.locations (id, name, type) FROM stdin;
1	1	shop
2	1 Склад	warehouse
\.


--
-- Data for Name: manufacturers; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.manufacturers (id, name, country, description) FROM stdin;
\.


--
-- Data for Name: promotion_products; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.promotion_products (id, promotion_id, product_id) FROM stdin;
\.


--
-- Data for Name: promotions; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.promotions (id, name, start_date, end_date, discount_percent, description, is_active) FROM stdin;
\.


--
-- Data for Name: sale_items; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.sale_items (id, sale_id, product_name, barcode, qty, price, total) FROM stdin;
1	3	Телефон 	082150618174	15.00	750000.00	11250000.00
\.


--
-- Data for Name: sales; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.sales (id, doc_number, date_created, total_sum, payment_type, cashier_name, location_id) FROM stdin;
1	CHK-1766088041	2025-12-19 01:00:41.3784	750000.00	Қолма-қол	Админ	1
2	CHK-1766089944	2025-12-19 01:32:24.44235	11250000.00	Қолма-қол	Админ	1
3	CHK-1766090061	2025-12-19 01:34:21.092597	11250000.00	Қолма-қол	Админ	1
4	RET-3	2025-12-19 01:36:40.242329	-11250000.00	ҚАЙТАРУ	Жүйе	1
\.


--
-- Data for Name: supplier_returns; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.supplier_returns (id, item_id, quantity, reason, date_created) FROM stdin;
\.


--
-- Data for Name: suppliers; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.suppliers (id, name, city, address, phone, email, region, is_supplier, comment) FROM stdin;
\.


--
-- Data for Name: write_offs; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.write_offs (id, item_id, quantity, reason, date_created) FROM stdin;
\.


--
-- Name: arrivals_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.arrivals_id_seq', 1, false);


--
-- Name: banned_goods_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.banned_goods_id_seq', 1, false);


--
-- Name: banned_items_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.banned_items_id_seq', 2, true);


--
-- Name: business_info_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.business_info_id_seq', 1, true);


--
-- Name: discounts_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.discounts_id_seq', 1, false);


--
-- Name: employees_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.employees_id_seq', 2, true);


--
-- Name: expenses_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.expenses_id_seq', 1, false);


--
-- Name: financial_docs_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.financial_docs_id_seq', 1, false);


--
-- Name: incoming_docs_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.incoming_docs_id_seq', 2, true);


--
-- Name: incoming_items_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.incoming_items_id_seq', 1, true);


--
-- Name: inventory_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.inventory_id_seq', 1, true);


--
-- Name: locations_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.locations_id_seq', 2, true);


--
-- Name: manufacturers_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.manufacturers_id_seq', 1, false);


--
-- Name: promotion_products_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.promotion_products_id_seq', 1, false);


--
-- Name: promotions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.promotions_id_seq', 1, false);


--
-- Name: sale_items_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.sale_items_id_seq', 1, true);


--
-- Name: sales_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.sales_id_seq', 4, true);


--
-- Name: supplier_returns_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.supplier_returns_id_seq', 1, false);


--
-- Name: suppliers_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.suppliers_id_seq', 1, false);


--
-- Name: write_offs_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.write_offs_id_seq', 5, true);


--
-- Name: arrivals arrivals_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.arrivals
    ADD CONSTRAINT arrivals_pkey PRIMARY KEY (id);


--
-- Name: banned_goods banned_goods_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.banned_goods
    ADD CONSTRAINT banned_goods_pkey PRIMARY KEY (id);


--
-- Name: banned_items banned_items_item_id_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.banned_items
    ADD CONSTRAINT banned_items_item_id_key UNIQUE (item_id);


--
-- Name: banned_items banned_items_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.banned_items
    ADD CONSTRAINT banned_items_pkey PRIMARY KEY (id);


--
-- Name: business_info business_info_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.business_info
    ADD CONSTRAINT business_info_pkey PRIMARY KEY (id);


--
-- Name: currency_rates currency_rates_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.currency_rates
    ADD CONSTRAINT currency_rates_pkey PRIMARY KEY (code);


--
-- Name: discounts discounts_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.discounts
    ADD CONSTRAINT discounts_pkey PRIMARY KEY (id);


--
-- Name: employees employees_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.employees
    ADD CONSTRAINT employees_pkey PRIMARY KEY (id);


--
-- Name: employees employees_username_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.employees
    ADD CONSTRAINT employees_username_key UNIQUE (username);


--
-- Name: expenses expenses_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.expenses
    ADD CONSTRAINT expenses_pkey PRIMARY KEY (id);


--
-- Name: financial_docs financial_docs_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.financial_docs
    ADD CONSTRAINT financial_docs_pkey PRIMARY KEY (id);


--
-- Name: incoming_docs incoming_docs_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.incoming_docs
    ADD CONSTRAINT incoming_docs_pkey PRIMARY KEY (id);


--
-- Name: incoming_items incoming_items_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.incoming_items
    ADD CONSTRAINT incoming_items_pkey PRIMARY KEY (id);


--
-- Name: inventory inventory_barcode_location_id_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.inventory
    ADD CONSTRAINT inventory_barcode_location_id_key UNIQUE (barcode, location_id);


--
-- Name: inventory inventory_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.inventory
    ADD CONSTRAINT inventory_pkey PRIMARY KEY (id);


--
-- Name: locations locations_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.locations
    ADD CONSTRAINT locations_pkey PRIMARY KEY (id);


--
-- Name: manufacturers manufacturers_name_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.manufacturers
    ADD CONSTRAINT manufacturers_name_key UNIQUE (name);


--
-- Name: manufacturers manufacturers_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.manufacturers
    ADD CONSTRAINT manufacturers_pkey PRIMARY KEY (id);


--
-- Name: promotion_products promotion_products_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.promotion_products
    ADD CONSTRAINT promotion_products_pkey PRIMARY KEY (id);


--
-- Name: promotions promotions_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.promotions
    ADD CONSTRAINT promotions_pkey PRIMARY KEY (id);


--
-- Name: sale_items sale_items_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.sale_items
    ADD CONSTRAINT sale_items_pkey PRIMARY KEY (id);


--
-- Name: sales sales_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.sales
    ADD CONSTRAINT sales_pkey PRIMARY KEY (id);


--
-- Name: supplier_returns supplier_returns_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.supplier_returns
    ADD CONSTRAINT supplier_returns_pkey PRIMARY KEY (id);


--
-- Name: suppliers suppliers_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.suppliers
    ADD CONSTRAINT suppliers_pkey PRIMARY KEY (id);


--
-- Name: write_offs write_offs_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.write_offs
    ADD CONSTRAINT write_offs_pkey PRIMARY KEY (id);


--
-- Name: arrivals arrivals_supplier_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.arrivals
    ADD CONSTRAINT arrivals_supplier_id_fkey FOREIGN KEY (supplier_id) REFERENCES public.suppliers(id);


--
-- Name: banned_goods banned_goods_product_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.banned_goods
    ADD CONSTRAINT banned_goods_product_id_fkey FOREIGN KEY (product_id) REFERENCES public.inventory(id);


--
-- Name: expenses expenses_location_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.expenses
    ADD CONSTRAINT expenses_location_id_fkey FOREIGN KEY (location_id) REFERENCES public.locations(id);


--
-- Name: expenses expenses_product_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.expenses
    ADD CONSTRAINT expenses_product_id_fkey FOREIGN KEY (product_id) REFERENCES public.inventory(id);


--
-- Name: incoming_docs incoming_docs_location_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.incoming_docs
    ADD CONSTRAINT incoming_docs_location_id_fkey FOREIGN KEY (location_id) REFERENCES public.locations(id);


--
-- Name: incoming_items incoming_items_doc_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.incoming_items
    ADD CONSTRAINT incoming_items_doc_id_fkey FOREIGN KEY (doc_id) REFERENCES public.incoming_docs(id) ON DELETE CASCADE;


--
-- Name: incoming_items incoming_items_product_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.incoming_items
    ADD CONSTRAINT incoming_items_product_id_fkey FOREIGN KEY (product_id) REFERENCES public.inventory(id);


--
-- Name: inventory inventory_location_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.inventory
    ADD CONSTRAINT inventory_location_id_fkey FOREIGN KEY (location_id) REFERENCES public.locations(id);


--
-- Name: promotion_products promotion_products_promotion_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.promotion_products
    ADD CONSTRAINT promotion_products_promotion_id_fkey FOREIGN KEY (promotion_id) REFERENCES public.promotions(id) ON DELETE CASCADE;


--
-- Name: sale_items sale_items_sale_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.sale_items
    ADD CONSTRAINT sale_items_sale_id_fkey FOREIGN KEY (sale_id) REFERENCES public.sales(id) ON DELETE CASCADE;


--
-- Name: sales sales_location_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.sales
    ADD CONSTRAINT sales_location_id_fkey FOREIGN KEY (location_id) REFERENCES public.locations(id);


--
-- Name: supplier_returns supplier_returns_item_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.supplier_returns
    ADD CONSTRAINT supplier_returns_item_id_fkey FOREIGN KEY (item_id) REFERENCES public.inventory(id);


--
-- PostgreSQL database dump complete
--

\unrestrict bvPtzz11a8xMZzlgHfq4IYyrC8vH2vsoN1BpFUPrq9rJ7wJEIpjtl5pFBUZQv1R

