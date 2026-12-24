--
-- PostgreSQL database dump
--


-- Dumped from database version 16.16 (Ubuntu 16.16-0ubuntu0.24.04.1)
-- Dumped by pg_dump version 16.16 (Ubuntu 16.16-0ubuntu0.24.04.1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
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
-- Name: agent_executions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.agent_executions (
    id character varying(36) NOT NULL,
    experiment_id integer NOT NULL,
    task_id integer NOT NULL,
    agent_type character varying(16) NOT NULL,
    seed integer NOT NULL,
    scenario character varying(32) NOT NULL,
    trial integer NOT NULL,
    planner_mode character varying(16) NOT NULL,
    success boolean NOT NULL,
    failure_reason text,
    steps_taken integer NOT NULL,
    energy_remaining integer NOT NULL,
    replans integer NOT NULL,
    duration_ms double precision NOT NULL,
    created_at timestamp without time zone DEFAULT now() NOT NULL,
    CONSTRAINT ck_exec_nonneg CHECK (((steps_taken >= 0) AND (energy_remaining >= 0))),
    CONSTRAINT ck_exec_replans CHECK (((replans >= 0) AND (replans <= 3)))
);


--
-- Name: agent_messages; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.agent_messages (
    id character varying(36) NOT NULL,
    execution_id character varying(36) NOT NULL,
    sequence integer NOT NULL,
    sender character varying(16) NOT NULL,
    receiver character varying(16) NOT NULL,
    message_type character varying(32) NOT NULL,
    content jsonb NOT NULL,
    sent_at character varying(40) NOT NULL,
    created_at timestamp without time zone DEFAULT now() NOT NULL
);


--
-- Name: agent_metrics; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.agent_metrics (
    id integer NOT NULL,
    execution_id character varying(36) NOT NULL,
    name character varying(40) NOT NULL,
    value double precision,
    created_at timestamp without time zone DEFAULT now() NOT NULL
);


--
-- Name: agent_metrics_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.agent_metrics_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: agent_metrics_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.agent_metrics_id_seq OWNED BY public.agent_metrics.id;


--
-- Name: alembic_version; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.alembic_version (
    version_num character varying(32) NOT NULL
);


--
-- Name: benchmark_tasks; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.benchmark_tasks (
    id integer NOT NULL,
    experiment_id integer NOT NULL,
    seed integer NOT NULL,
    definition jsonb NOT NULL,
    optimal_steps integer NOT NULL,
    created_at timestamp without time zone DEFAULT now() NOT NULL
);


--
-- Name: benchmark_tasks_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.benchmark_tasks_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: benchmark_tasks_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.benchmark_tasks_id_seq OWNED BY public.benchmark_tasks.id;


--
-- Name: comparison_results; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.comparison_results (
    id integer NOT NULL,
    experiment_id integer NOT NULL,
    comparison jsonb NOT NULL,
    created_at timestamp without time zone DEFAULT now() NOT NULL
);


--
-- Name: comparison_results_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.comparison_results_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: comparison_results_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.comparison_results_id_seq OWNED BY public.comparison_results.id;


--
-- Name: execution_steps; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.execution_steps (
    id integer NOT NULL,
    execution_id character varying(36) NOT NULL,
    step_index integer NOT NULL,
    action character varying(64) NOT NULL,
    ok boolean NOT NULL,
    result text NOT NULL,
    error_type character varying(32),
    energy integer NOT NULL,
    state jsonb NOT NULL,
    created_at timestamp without time zone DEFAULT now() NOT NULL
);


--
-- Name: execution_steps_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.execution_steps_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: execution_steps_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.execution_steps_id_seq OWNED BY public.execution_steps.id;


--
-- Name: execution_traces; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.execution_traces (
    id integer NOT NULL,
    execution_id character varying(36) NOT NULL,
    trace jsonb NOT NULL,
    created_at timestamp without time zone DEFAULT now() NOT NULL
);


--
-- Name: execution_traces_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.execution_traces_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: execution_traces_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.execution_traces_id_seq OWNED BY public.execution_traces.id;


--
-- Name: experiments; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.experiments (
    id integer NOT NULL,
    name character varying(120) NOT NULL,
    kind character varying(16) NOT NULL,
    status character varying(16) NOT NULL,
    config jsonb NOT NULL,
    total integer NOT NULL,
    completed integer NOT NULL,
    error text,
    created_at timestamp without time zone DEFAULT now() NOT NULL,
    CONSTRAINT ck_exp_kind CHECK (((kind)::text = ANY ((ARRAY['benchmark'::character varying, 'single'::character varying])::text[]))),
    CONSTRAINT ck_exp_status CHECK (((status)::text = ANY ((ARRAY['created'::character varying, 'queued'::character varying, 'running'::character varying, 'completed'::character varying, 'failed'::character varying])::text[])))
);


--
-- Name: experiments_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.experiments_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: experiments_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.experiments_id_seq OWNED BY public.experiments.id;


--
-- Name: fault_events; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.fault_events (
    id integer NOT NULL,
    execution_id character varying(36) NOT NULL,
    step integer NOT NULL,
    kind character varying(32) NOT NULL,
    detail text NOT NULL,
    created_at timestamp without time zone DEFAULT now() NOT NULL
);


--
-- Name: fault_events_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.fault_events_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: fault_events_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.fault_events_id_seq OWNED BY public.fault_events.id;


--
-- Name: model_usage; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.model_usage (
    id integer NOT NULL,
    execution_id character varying(36) NOT NULL,
    role character varying(16) NOT NULL,
    planner character varying(16) NOT NULL,
    input_tokens integer,
    output_tokens integer,
    prompt_chars integer NOT NULL,
    created_at timestamp without time zone DEFAULT now() NOT NULL
);


--
-- Name: model_usage_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.model_usage_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: model_usage_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.model_usage_id_seq OWNED BY public.model_usage.id;


--
-- Name: users; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.users (
    id integer NOT NULL,
    username character varying(64) NOT NULL,
    password_hash character varying(200) NOT NULL,
    role character varying(16) NOT NULL,
    created_at timestamp without time zone DEFAULT now() NOT NULL,
    CONSTRAINT ck_user_role CHECK (((role)::text = ANY ((ARRAY['viewer'::character varying, 'operator'::character varying, 'admin'::character varying])::text[])))
);


--
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.users_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: users_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.users_id_seq OWNED BY public.users.id;


--
-- Name: agent_metrics id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agent_metrics ALTER COLUMN id SET DEFAULT nextval('public.agent_metrics_id_seq'::regclass);


--
-- Name: benchmark_tasks id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.benchmark_tasks ALTER COLUMN id SET DEFAULT nextval('public.benchmark_tasks_id_seq'::regclass);


--
-- Name: comparison_results id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comparison_results ALTER COLUMN id SET DEFAULT nextval('public.comparison_results_id_seq'::regclass);


--
-- Name: execution_steps id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.execution_steps ALTER COLUMN id SET DEFAULT nextval('public.execution_steps_id_seq'::regclass);


--
-- Name: execution_traces id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.execution_traces ALTER COLUMN id SET DEFAULT nextval('public.execution_traces_id_seq'::regclass);


--
-- Name: experiments id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.experiments ALTER COLUMN id SET DEFAULT nextval('public.experiments_id_seq'::regclass);


--
-- Name: fault_events id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.fault_events ALTER COLUMN id SET DEFAULT nextval('public.fault_events_id_seq'::regclass);


--
-- Name: model_usage id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.model_usage ALTER COLUMN id SET DEFAULT nextval('public.model_usage_id_seq'::regclass);


--
-- Name: users id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);


--
-- Name: agent_executions agent_executions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agent_executions
    ADD CONSTRAINT agent_executions_pkey PRIMARY KEY (id);


--
-- Name: agent_messages agent_messages_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agent_messages
    ADD CONSTRAINT agent_messages_pkey PRIMARY KEY (id);


--
-- Name: agent_metrics agent_metrics_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agent_metrics
    ADD CONSTRAINT agent_metrics_pkey PRIMARY KEY (id);


--
-- Name: alembic_version alembic_version_pkc; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.alembic_version
    ADD CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num);


--
-- Name: benchmark_tasks benchmark_tasks_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.benchmark_tasks
    ADD CONSTRAINT benchmark_tasks_pkey PRIMARY KEY (id);


--
-- Name: comparison_results comparison_results_experiment_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comparison_results
    ADD CONSTRAINT comparison_results_experiment_id_key UNIQUE (experiment_id);


--
-- Name: comparison_results comparison_results_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comparison_results
    ADD CONSTRAINT comparison_results_pkey PRIMARY KEY (id);


--
-- Name: execution_steps execution_steps_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.execution_steps
    ADD CONSTRAINT execution_steps_pkey PRIMARY KEY (id);


--
-- Name: execution_traces execution_traces_execution_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.execution_traces
    ADD CONSTRAINT execution_traces_execution_id_key UNIQUE (execution_id);


--
-- Name: execution_traces execution_traces_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.execution_traces
    ADD CONSTRAINT execution_traces_pkey PRIMARY KEY (id);


--
-- Name: experiments experiments_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.experiments
    ADD CONSTRAINT experiments_pkey PRIMARY KEY (id);


--
-- Name: fault_events fault_events_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.fault_events
    ADD CONSTRAINT fault_events_pkey PRIMARY KEY (id);


--
-- Name: model_usage model_usage_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.model_usage
    ADD CONSTRAINT model_usage_pkey PRIMARY KEY (id);


--
-- Name: agent_metrics uq_metric; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agent_metrics
    ADD CONSTRAINT uq_metric UNIQUE (execution_id, name);


--
-- Name: execution_steps uq_step; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.execution_steps
    ADD CONSTRAINT uq_step UNIQUE (execution_id, step_index);


--
-- Name: benchmark_tasks uq_task_seed; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.benchmark_tasks
    ADD CONSTRAINT uq_task_seed UNIQUE (experiment_id, seed);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: users users_username_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_username_key UNIQUE (username);


--
-- Name: ix_agent_executions_experiment_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_agent_executions_experiment_id ON public.agent_executions USING btree (experiment_id);


--
-- Name: ix_agent_executions_task_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_agent_executions_task_id ON public.agent_executions USING btree (task_id);


--
-- Name: ix_agent_messages_execution_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_agent_messages_execution_id ON public.agent_messages USING btree (execution_id);


--
-- Name: ix_agent_metrics_execution_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_agent_metrics_execution_id ON public.agent_metrics USING btree (execution_id);


--
-- Name: ix_benchmark_tasks_experiment_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_benchmark_tasks_experiment_id ON public.benchmark_tasks USING btree (experiment_id);


--
-- Name: ix_exec_group; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_exec_group ON public.agent_executions USING btree (agent_type, seed, scenario);


--
-- Name: ix_execution_steps_execution_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_execution_steps_execution_id ON public.execution_steps USING btree (execution_id);


--
-- Name: ix_experiments_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_experiments_status ON public.experiments USING btree (status);


--
-- Name: ix_fault_events_execution_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_fault_events_execution_id ON public.fault_events USING btree (execution_id);


--
-- Name: ix_model_usage_execution_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_model_usage_execution_id ON public.model_usage USING btree (execution_id);


--
-- Name: agent_executions agent_executions_experiment_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agent_executions
    ADD CONSTRAINT agent_executions_experiment_id_fkey FOREIGN KEY (experiment_id) REFERENCES public.experiments(id) ON DELETE CASCADE;


--
-- Name: agent_executions agent_executions_task_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agent_executions
    ADD CONSTRAINT agent_executions_task_id_fkey FOREIGN KEY (task_id) REFERENCES public.benchmark_tasks(id) ON DELETE CASCADE;


--
-- Name: agent_messages agent_messages_execution_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agent_messages
    ADD CONSTRAINT agent_messages_execution_id_fkey FOREIGN KEY (execution_id) REFERENCES public.agent_executions(id) ON DELETE CASCADE;


--
-- Name: agent_metrics agent_metrics_execution_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agent_metrics
    ADD CONSTRAINT agent_metrics_execution_id_fkey FOREIGN KEY (execution_id) REFERENCES public.agent_executions(id) ON DELETE CASCADE;


--
-- Name: benchmark_tasks benchmark_tasks_experiment_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.benchmark_tasks
    ADD CONSTRAINT benchmark_tasks_experiment_id_fkey FOREIGN KEY (experiment_id) REFERENCES public.experiments(id) ON DELETE CASCADE;


--
-- Name: comparison_results comparison_results_experiment_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comparison_results
    ADD CONSTRAINT comparison_results_experiment_id_fkey FOREIGN KEY (experiment_id) REFERENCES public.experiments(id) ON DELETE CASCADE;


--
-- Name: execution_steps execution_steps_execution_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.execution_steps
    ADD CONSTRAINT execution_steps_execution_id_fkey FOREIGN KEY (execution_id) REFERENCES public.agent_executions(id) ON DELETE CASCADE;


--
-- Name: execution_traces execution_traces_execution_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.execution_traces
    ADD CONSTRAINT execution_traces_execution_id_fkey FOREIGN KEY (execution_id) REFERENCES public.agent_executions(id) ON DELETE CASCADE;


--
-- Name: fault_events fault_events_execution_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.fault_events
    ADD CONSTRAINT fault_events_execution_id_fkey FOREIGN KEY (execution_id) REFERENCES public.agent_executions(id) ON DELETE CASCADE;


--
-- Name: model_usage model_usage_execution_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.model_usage
    ADD CONSTRAINT model_usage_execution_id_fkey FOREIGN KEY (execution_id) REFERENCES public.agent_executions(id) ON DELETE CASCADE;


--
-- PostgreSQL database dump complete
--


