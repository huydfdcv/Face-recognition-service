--
-- PostgreSQL database dump
--

-- Dumped from database version 17.5
-- Dumped by pg_dump version 17.5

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
-- Name: invalidated_token; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.invalidated_token (
    id uuid NOT NULL,
    expiry_time date
);


--
-- Name: topics; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.topics (
    id integer NOT NULL,
    name character varying(255),
    created_at timestamp without time zone,
    updated_at timestamp without time zone
);


--
-- Name: topics_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.topics_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: topics_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.topics_id_seq OWNED BY public.topics.id;


--
-- Name: users; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.users (
    id uuid NOT NULL,
    email character varying(255) NOT NULL,
    first_name character varying(100),
    last_name character varying(100),
    phone_number character varying(20),
    birth_day date,
    gender character varying(20),
    password character varying(255),
    role character varying(20),
    created_at timestamp without time zone,
    updated_at timestamp without time zone
);


--
-- Name: vocabularies; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.vocabularies (
    id integer NOT NULL,
    word character varying(255),
    pronunciation character varying(255),
    part_of_speech character varying(50),
    definition text,
    example text,
    topic_id integer,
    created_at timestamp without time zone,
    updated_at timestamp without time zone
);


--
-- Name: vocabulary_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.vocabulary_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: vocabulary_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.vocabulary_id_seq OWNED BY public.vocabularies.id;


--
-- Name: topics id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.topics ALTER COLUMN id SET DEFAULT nextval('public.topics_id_seq'::regclass);


--
-- Name: vocabularies id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.vocabularies ALTER COLUMN id SET DEFAULT nextval('public.vocabulary_id_seq'::regclass);


--
-- Data for Name: invalidated_token; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.invalidated_token (id, expiry_time) FROM stdin;
\.


--
-- Data for Name: topics; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.topics (id, name, created_at, updated_at) FROM stdin;
1	Topic 1	\N	\N
2	Topic 2	\N	\N
3	Topic 3	\N	\N
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.users (id, email, first_name, last_name, phone_number, birth_day, gender, password, role, created_at, updated_at) FROM stdin;
dab72f8d-20ae-494e-abfa-a130fb423f62	admin@example.com	Admin	One	0123456789	1990-01-01	MALE	$2a$10$MGkIBk6YKq1.JAG4JEZpgea/LkoHr1ivwZNUJcep0ipt1jEOErzZm	ADMIN	2025-07-31 02:17:13.521723	\N
d6cbbb03-aedd-4fa2-a89b-360cc491162d	user@example.com	User	Two	0987654321	1995-05-15	FEMALE	$2a$10$5Mvy9mw1ZXhQ.NT0dAAa6uw4ms02Nqjg.Bg0YMga.pId2MO9ld7ku	USER	2025-07-31 02:17:13.521723	\N
2979b7e2-edd8-4bb0-9927-b89ee551c5f8	manager@example.com	Manager	Three	0112233445	1988-08-20	OTHER	$2a$10$LQmDvzekxK2MeWz1BPa6AeiPdF1FiiVAdmVOqqPLvCSQzITnazzJG	MANAGER	2025-07-31 02:17:13.521723	\N
\.


--
-- Data for Name: vocabularies; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.vocabularies (id, word, pronunciation, part_of_speech, definition, example, topic_id, created_at, updated_at) FROM stdin;
1	Word_1_1	/word_1/	noun	Definition 1	Example 1	1	2025-07-31 00:00:00	\N
2	Word_1_2	/word_2/	noun	Definition 2	Example 2	1	2025-07-31 00:00:00	\N
3	Word_1_3	/word_3/	noun	Definition 3	Example 3	1	2025-07-31 00:00:00	\N
4	Word_1_4	/word_4/	noun	Definition 4	Example 4	1	2025-07-31 00:00:00	\N
5	Word_1_5	/word_5/	noun	Definition 5	Example 5	1	2025-07-31 00:00:00	\N
6	Word_1_6	/word_6/	noun	Definition 6	Example 6	1	2025-07-31 00:00:00	\N
7	Word_1_7	/word_7/	noun	Definition 7	Example 7	1	2025-07-31 00:00:00	\N
8	Word_1_8	/word_8/	noun	Definition 8	Example 8	1	2025-07-31 00:00:00	\N
9	Word_1_9	/word_9/	noun	Definition 9	Example 9	1	2025-07-31 00:00:00	\N
10	Word_1_10	/word_10/	noun	Definition 10	Example 10	1	2025-07-31 00:00:00	\N
11	Word_2_1	/word_1/	noun	Definition 1	Example 1	2	2025-07-31 00:00:00	\N
12	Word_2_2	/word_2/	noun	Definition 2	Example 2	2	2025-07-31 00:00:00	\N
13	Word_2_3	/word_3/	noun	Definition 3	Example 3	2	2025-07-31 00:00:00	\N
14	Word_2_4	/word_4/	noun	Definition 4	Example 4	2	2025-07-31 00:00:00	\N
15	Word_2_5	/word_5/	noun	Definition 5	Example 5	2	2025-07-31 00:00:00	\N
16	Word_2_6	/word_6/	noun	Definition 6	Example 6	2	2025-07-31 00:00:00	\N
17	Word_2_7	/word_7/	noun	Definition 7	Example 7	2	2025-07-31 00:00:00	\N
18	Word_2_8	/word_8/	noun	Definition 8	Example 8	2	2025-07-31 00:00:00	\N
19	Word_2_9	/word_9/	noun	Definition 9	Example 9	2	2025-07-31 00:00:00	\N
20	Word_2_10	/word_10/	noun	Definition 10	Example 10	2	2025-07-31 00:00:00	\N
21	Word_3_1	/word_1/	noun	Definition 1	Example 1	3	2025-07-31 00:00:00	\N
22	Word_3_2	/word_2/	noun	Definition 2	Example 2	3	2025-07-31 00:00:00	\N
23	Word_3_3	/word_3/	noun	Definition 3	Example 3	3	2025-07-31 00:00:00	\N
24	Word_3_4	/word_4/	noun	Definition 4	Example 4	3	2025-07-31 00:00:00	\N
25	Word_3_5	/word_5/	noun	Definition 5	Example 5	3	2025-07-31 00:00:00	\N
26	Word_3_6	/word_6/	noun	Definition 6	Example 6	3	2025-07-31 00:00:00	\N
27	Word_3_7	/word_7/	noun	Definition 7	Example 7	3	2025-07-31 00:00:00	\N
28	Word_3_8	/word_8/	noun	Definition 8	Example 8	3	2025-07-31 00:00:00	\N
29	Word_3_9	/word_9/	noun	Definition 9	Example 9	3	2025-07-31 00:00:00	\N
30	Word_3_10	/word_10/	noun	Definition 10	Example 10	3	2025-07-31 00:00:00	\N
\.


--
-- Name: topics_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.topics_id_seq', 3, true);


--
-- Name: vocabulary_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.vocabulary_id_seq', 30, true);


--
-- Name: invalidated_token invalidated_token_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.invalidated_token
    ADD CONSTRAINT invalidated_token_pkey PRIMARY KEY (id);


--
-- Name: topics topics_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.topics
    ADD CONSTRAINT topics_pkey PRIMARY KEY (id);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: vocabularies vocabulary_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.vocabularies
    ADD CONSTRAINT vocabulary_pkey PRIMARY KEY (id);


--
-- Name: vocabularies vocabulary_topic_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.vocabularies
    ADD CONSTRAINT vocabulary_topic_id_fkey FOREIGN KEY (topic_id) REFERENCES public.topics(id);


--
-- PostgreSQL database dump complete
--

-- Set timezone to Hanoi (UTC+7)
SET TIME ZONE 'Asia/Ho_Chi_Minh';

--
-- Name: recognition_history; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.recognition_history (
    id uuid NOT NULL,
    user_id character varying(255),
    recognition_timestamp TIMESTAMP,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

--
-- Name: recognition_history recognition_history_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.recognition_history
    ADD CONSTRAINT recognition_history_pkey PRIMARY KEY (id);