// File: init.js
// Description: Initialization script for the Mongo database
// Author: Prashant Tawde

const catalog = db.getSiblingDB("nexus_catalog");

catalog.createUser({
    user: "catalog_app",
    pwd: process.env.MONGO_CATALOG_PASSWORD,
    roles: [
        {
            role: "readWrite",
            db: "nexus_catalog"
        }
    ]
});

catalog.products.createIndex(
    { product_id: 1 },
    { unique: true }
);

catalog.products.createIndex({
    name: "text",
    description: "text"
});