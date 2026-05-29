package main

import (
	"log"
	"net/http"
	"os"

	"github.com/gin-gonic/gin"
)

func main() {
	port := os.Getenv("SERVICE_PORT")
	if port == "" {
		port = "8006"
	}

	r := gin.Default()

	// CORS
	r.Use(func(c *gin.Context) {
		c.Header("Access-Control-Allow-Origin", "*")
		c.Header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
		c.Header("Access-Control-Allow-Headers", "Content-Type, Authorization")
		if c.Request.Method == "OPTIONS" {
			c.AbortWithStatus(http.StatusNoContent)
			return
		}
		c.Next()
	})

	// Routes
	r.GET("/health", func(c *gin.Context) {
		c.JSON(http.StatusOK, gin.H{
			"status":  "healthy",
			"service": "config-service",
		})
	})

	r.GET("/", func(c *gin.Context) {
		c.JSON(http.StatusOK, gin.H{
			"service": "PCB工厂冷量仿真 - 配置管理服务",
			"version": "1.0.0",
		})
	})

	api := r.Group("/api/v1")
	{
		api.GET("/config/:key", getConfig)
		api.PUT("/config/:key", updateConfig)
		api.GET("/config", listConfigs)
	}

	log.Printf("Config service starting on port %s", port)
	if err := r.Run(":" + port); err != nil {
		log.Fatalf("Failed to start server: %v", err)
	}
}

type ConfigEntry struct {
	Key   string `json:"key"`
	Value string `json:"value"`
}

func getConfig(c *gin.Context) {
	key := c.Param("key")
	// TODO: implement database lookup
	c.JSON(http.StatusOK, gin.H{"key": key, "value": ""})
}

func updateConfig(c *gin.Context) {
	key := c.Param("key")
	var entry ConfigEntry
	if err := c.ShouldBindJSON(&entry); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}
	// TODO: implement database upsert
	c.JSON(http.StatusOK, gin.H{"key": key, "value": entry.Value, "updated": true})
}

func listConfigs(c *gin.Context) {
	// TODO: implement database query
	c.JSON(http.StatusOK, gin.H{"configs": []ConfigEntry{}})
}
