
from fastapi import FastAPI
from strawberry.fastapi import GraphQLRouter
import strawberry

from app.resolvers import Query, Mutation
from app.context import get_context


# Create GraphQL schema
schema = strawberry.Schema(
    query=Query,
    mutation=Mutation
)


# Create GraphQL router
graphql_app = GraphQLRouter(
    schema,
    context_getter=get_context
)


# Create FastAPI application
app = FastAPI(
    title="User Directory GraphQL Microservice",
    description="A GraphQL API for managing users and profiles",
    version="1.0.0"
)


# Connect GraphQL endpoint
app.include_router(
    graphql_app,
    prefix="/graphql"
)


@app.get("/")
async def home():
    return {
        "message": "User Directory GraphQL Microservice is running!"
    }
