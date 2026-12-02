// File: Admin.jsx
// Description: Admin page where products can be added, deleted, modified,
//              and stock can be updated.
// Author: Seth Vruvides

import ErrorPopup from "../components/ErrorPopup";
import {useEffect, useRef, useState} from "react";
import {useNavigate} from "react-router-dom";
import { apiRequest } from "../services/api.js";
import Header from "../components/Header";
import "../styles/Admin.css";

export default function Admin(){
    const navigate = useNavigate();
    const productDialog = useRef(null);
    const [formOpen, setFormOpen] = useState(false);
    const [products, setProducts] = useState([]);
    const [selectedProduct, setSelectedProduct] = useState(null);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState("");
    const [message, setMessage] = useState("");

    const emptyForm = {
        name: "",
        description: "",
        category: "",
        price: "",
        stock: "",
    };

    const [form, setForm] = useState(emptyForm);

    //Check administrator permissions and retrieve products
    useEffect(() => {
        async function initializeAdmin(){
            try{
                const authData = await apiRequest("/auth/me");
                if(!authData.user || !authData.user.isAdmin){
                    navigate("/login");
                    return;
                }

                const productData = await apiRequest("/products");

                setProducts(productData);
            } catch(error){
                setError(error.message);
            } finally{
                setLoading(false);
            }
        }

        initializeAdmin();
    }, [navigate]);

    //Update form fields when input changes
    function handleChange(event){
        const {name, value} = event.target;
        
        setForm((previousForm) => ({
            ...previousForm, 
            [name]: value,
        }));
    }

    function openProductForm(){
        productDialog.current.showModal();
        setFormOpen(true);
    }

    //Select existing product to edit
    function handleEdit(product){
        setSelectedProduct(product);

        setForm({
            name: product.name,
            description: product.description,
            category: product.category,
            price: product.price,
            stock: product.stock,
        });

        setError("");
        setMessage("");
        openProductForm();
    }

    //Clear form to prepare for new product
    function handleNewProduct(){
        setSelectedProduct(null);
        setForm(emptyForm);
        setError("");
        setMessage("");
        openProductForm();
    }

    //Save new product / update existing one
    async function handleSubmit(event){
        event.preventDefault();

        setError("");
        setMessage("");

        const price = Number(form.price);
        const stock = Number(form.stock);

        if(
            !form.name.trim() || 
            !form.category.trim() ||
            !Number.isFinite(price) ||
            price < 0 ||
            !Number.isInteger(stock) ||
            stock < 0
        ){
            setError("Please enter valid product information.");
            return;
        }

        const productData = {
            name: form.name.trim(),
            description: form.description.trim(),
            category: form.category.trim(),
            price,
            stock,
        };

        setSaving(true);

        try{
            if(selectedProduct){
                await apiRequest(
                    `/products/${selectedProduct.id}`,
                productData,
            "PUT"
        );

        setMessage("Product updated successfully.");
            }else{
                await apiRequest(
                    "/products",
                    productData,
                    "POST"
                );

                setMessage("Product added successfully.");
            }

            const updatedProducts = await apiRequest("/products");

            setProducts(updatedProducts);
            setSelectedProduct(null);
            setForm(emptyForm);
            productDialog.current.close();
        }catch(error){
            setError(error.message);
        }finally{
            setSaving(false);
        }
    }

    //Delete product from inventory
    async function handleDelete(productID){
        const confirmed = window.confirm("Are you sure you want to delete this product?");

        if(!confirmed){
            return;
        }

        setError("");
        setMessage("");

        try{
            await apiRequest(
                `/products/${productID}`,
                null,
                "DELETE"
            );

            const updatedProducts = await apiRequest("/products");

            setProducts(updatedProducts);

            if(selectedProduct?.id === productID){
                setSelectedProduct(null);
                setForm(emptyForm);
            }

            setMessage("Product deleted successfully.");
        }catch(error){
            setError(error.message);
        }
    }

    if(loading){
        return(
            <div>
                <Header />
                <div className = "main-content admin-panel">
                    <p> Loading admin dashboard...</p>
                </div>
            </div>
        );
    }

    return(
        <div>
            <Header />
            <div className = "main-content admin-panel">
                <div className = "admin-page">
                    <h2> Admin Dashboard</h2>
                    <h3> Inventory Management</h3>

                    <ErrorPopup message={formOpen ? "" : error} />
                    {message && <p role = "status">{message}</p>}
                    {/* Inventory Summary */}
                    <div className = "admin-summary">
                        <div>
                            <h4> Total Products</h4>
                            <p>{products.length}</p>
                        </div>
                        <div>
                            <h4> Low Stock</h4>
                            <p>
                                {products.filter((product) => product.stock > 0 && product.stock <= 5).length}
                            </p>
                        </div>

                        <div>
                            <h4> Out of Stock</h4>
                            <p>
                                {products.filter((product) => product.stock === 0).length}
                            </p>
                        </div>
                    </div>

                    {/* Product Inventory */}

                    <div className = "admin-inventory">
                        <h3> Product Inventory </h3>

                        <button 
                            type = "button"
                            onClick = {handleNewProduct}
                            >
                                Add New Product
                            </button>

                            {products.length === 0 ? (
                                <p> No products found.</p>
                            ):(
                                <div className="admin-inventory-table">
                                <table>
                                    <thead>
                                        <tr>
                                            <th>ID</th>
                                            <th>Name</th>
                                            <th>Category</th>
                                            <th>Price</th>
                                            <th>Stock</th>
                                            <th>Actions</th>
                                        </tr>
                                    </thead>

                                    <tbody>
                                        {products.map((product) => (
                                            <tr key = {product.id}>
                                                <td>{product.id}</td>
                                                <td>{product.name}</td>
                                                <td>{product.category}</td>
                                                <td>${Number(product.price).toFixed(2)}</td>
                                                <td>{product.stock}</td>

                                                <td>
                                                    <button 
                                                    type = "button"
                                                    onClick = {() => handleEdit(product)}
                                                    >
                                                        Edit
                                                    </button>

                                                    <button 
                                                    type = "button"
                                                    onClick = {() => handleDelete(product.id)}
                                                    >
                                                        Delete
                                                    </button>
                                                </td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                                </div>
                            )}
                    </div>

                    {/* ADD / Edit Product Form */}

                    <dialog
                        ref={productDialog}
                        className="admin-form"
                        aria-labelledby="admin-form-title"
                        onCancel={(event) => {
                            if (saving) event.preventDefault();
                        }}
                        onClose={() => {
                            setFormOpen(false);
                            setError("");
                        }}
                    >
                        <h3 id="admin-form-title">
                            {selectedProduct ? "Edit Product" : "Add New Product"}
                        </h3>

                        {formOpen && error && <p role="alert">{error}</p>}
                        <form onSubmit = {handleSubmit}>
                            <label htmlFor = "name" > Product Name </label>
                            <input 
                            id = "name"
                            name = "name"
                            type = "text"
                            placeholder = "Product name"
                            value = {form.name}
                            onChange = {handleChange}
                            required
                            />

                            <label htmlFor = "description">Description</label>
                            <textarea 
                                id = "description"
                                name = "description"
                                placeholder = "Product description"
                                value = {form.description}
                                onChange = {handleChange}
                                />

                            <label htmlFor = "category">Category</label>
                            <input
                                id = "category"
                                name = "category"
                                type = "text"
                                placeholder = "Product category"
                                value = {form.category}
                                onChange = {handleChange}
                                required
                                />

                            <label htmlFor = "price">Price ($)</label>
                            <input 
                                id = "price"
                                name = "price"
                                type = "number"
                                min = "0"
                                step = "0.01"
                                placeholder = "0.00"
                                value = {form.price}
                                onChange = {handleChange}
                                required
                                />

                            <label htmlFor = "stock">Stock Quantity</label>
                            <input
                                id = "stock"
                                name = "stock"
                                type = "number"
                                min = "0"
                                step = "1"
                                placeholder = "0"
                                value = {form.stock}
                                onChange = {handleChange}
                                required
                                />
                            
                            <button type = "submit" disabled = {saving}>
                                {saving ? "Saving..." : selectedProduct ? "Save Changes" : "Add Product"}
                            </button>

                            <button
                                type="button"
                                disabled={saving}
                                onClick={() => productDialog.current.close()}
                            >
                                Cancel
                            </button>
                        </form>
                    </dialog>
                </div>
            </div>
        </div>
    );
}