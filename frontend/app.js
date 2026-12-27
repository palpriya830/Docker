
const express = require("express");
const axios = require("axios");
const path = require("path");

const app = express();

const PORT = 3000;
const FLASK_URL = process.env.FLASK_URL || "http://127.0.0.1:9000";

// Middleware to parse incoming JSON
app.use(express.json());

// Serve frontend HTML files
app.use(express.static(path.join(__dirname, "public")));

// Handle To-Do form submission
app.post("/submittodoitem", async (req, res) => {
    try {
        // Receive data from frontend
        const todoData = req.body;

        // Forward data to Flask backend
        const response = await axios.post(
            `${FLASK_URL}/submittodoitem`,
            todoData
        );

        // Send Flask response back to browser
        res.status(response.status).json(response.data);

    } catch (error) {

        // Handle errors returned by Flask
        if (error.response) {
            return res.status(error.response.status).json(
                error.response.data
            );
        }

        // Handle connection errors
        console.error("Flask connection error:", error.message);

        res.status(500).json({
            error: "Unable to connect to Flask backend"
        });
    }
});

// Start Express server
app.listen(PORT, () => {
    console.log(`Express server running on http://localhost:${PORT}`);
});
