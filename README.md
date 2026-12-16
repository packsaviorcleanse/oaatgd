> 📡 **free trading signals — daily picks** · [open →](https://194-242-56-10.sslip.io/m/gh)

# Python Modular Monolith (message-bus)
> **Note:**
> This branch uses a Message Bus Design approach, where communication between modules is handled via an in-memory message bus.
> To see the implementation through a message broker, switch to the **message-broker** branch.

## Overview

This project demonstrates how to build a **modular monolith** in Python without relying on architecture-specific frameworks, based on my production experience.

This branch uses the in-memory approach:

* **In-memory Message Bus** as an event processing mechanism
* **In-memory direct calls** between modules

If you have not yet decided whether your system will grow into microservices in the near future but still want to move in that direction, this approach is recommended. Event handling is built around an in-memory queue, which offers two key benefits: it separates responsibilities and centralizes them around a specific domain, while keeping low coupling and high cohesion between them—as in a microservice architecture—and retaining the development simplicity of a monolith.

The application runs as a single monolithic process:

* **web** - serves HTTP requests using **FastAPI** and handles events that occur in-process

## Module Architecture

The example modules follow a **Vertical Slice Architecture** combined with **Domain-Driven Design (DDD)** and **CQRS** (Command/Query Handlers).

Each module also contains dedicated **event handlers** responsible for processing events that the **MessageBus** can resolve and call.

This architecture provides strong modularity and scalability.

However, using DDD inside every module is **not required**. Each module is free to adopt a different internal architecture when appropriate—for example, a traditional CRUD/service-based approach. This flexibility allows choosing the level of architectural complexity that best matches the complexity of the domain.

## Event Publishing

Events are published manually from the application layer directly within the handler. Handlers receive the **MessageBus** object through dependency injection.

This allows publishing not only domain events produced by domain entities but also application-level events when necessary—for example, during batch processing operations.

Event resolution happens lazily on the first call to the **MessageBus.publish()** method. Events are handled in FIFO queue order, and a single event can be processed by multiple linked handlers.

Splitting the base event types into **Domain** and **Consumer** subtypes removes the need for a shared event class store or for importing events from one module's domain into another module's handlers. It also allows filtering information so that each handler receives only the data it actually needs.

## Transactional Consistency

The Unit of Work implementation supports nested context scopes that share the same database transaction. This helps maintain transactional consistency during direct inter-module calls.

## Direct Module Communication

Direct communication between modules is performed through dedicated **Public Gateway** interfaces.

A module depends only on another module's public Gateway. Importing a module's public Gateway is the **only recommended inter-module import** within the project.

## Dependency Registration
This project uses **Dishka** as a DI framework, because it allows dependencies to be resolved through their annotations. This is crucial for the current approach, as it makes possible to resolve dependencies of the event handlers being called inside the MessageBus in-fly, passing them as arguments. It is still possible to use MessageBus by developing your own DI container if you don't want any external DI framework within your project.

Dependency providers are defined inside each module's **bootstrap.py** file.

The implementation of providers for the application's core dependencies, wiring, and creation of the DI container are handled in the **bootstrap.py** file located at the root of the src directory.

## Stack

- Python 3.13
- FastAPI
- PostgreSQL
- Dishka
- Docker
- Alembic

## Project Structure

```
src/
    core/
    modules/
    shared/
    bootstrap.py
    main.py
tests/
    unit/
```


## Settings

Create `.env` file

```
DB_HOST=...
DB_PORT=...
DB_NAME='...'
DB_USER='...'
DB_PASSWORD='...'
```

## Launch

Locally
- Install PgAdmin, launch it and create database
- Configure .env variables according to your preferences
- Install uv
```bash
uv sync
uv run -m uvicorn src.main:app  --no-access-log
```

Docker

```bash
docker compose up --build
```

## Migrations

Create

```bash
alembic revision --autogenerate
```

Apply

```bash
alembic upgrade head
```

## Testing

```bash
uv run pytest
```


## Linters/Formatters

```bash
uv run ruff check .
uv run ruff format .
uv run mypy .
```

## API

After launch:

- Swagger: `/docs`


---

### 📡 Daily signals

- free trading signals — daily picks → https://194-242-56-10.sslip.io/m/gh
- [Get the picks →](https://194-242-56-10.sslip.io/m/gh)
