import { useEffect, useRef, useState, forwardRef, useImperativeHandle } from 'react'
import * as fabric from 'fabric'

const CarouselCanvas = forwardRef(({ carouselSlides = [], onSlidesUpdate, brandingStyles = null, format = null }, ref) => {
  const canvasRef = useRef(null)
  const [canvas, setCanvas] = useState(null)
  const [selectedCard, setSelectedCard] = useState(null)
  const [isGeneratingBackground, setIsGeneratingBackground] = useState(false)

  // Default format if none provided
  const defaultFormat = {
    canvasWidth: 1400,
    canvasHeight: 900,
    cardWidth: 320,
    cardHeight: 400
  }
  
  const currentFormat = format || defaultFormat

  // Expose functions to parent component
  useImperativeHandle(ref, () => ({
    exportIndividualCards: exportIndividualCards,
    exportAsImages: exportAsImages,
    exportAsPDF: exportAsPDF,
    exportAsVideo: exportAsVideo
  }))

  // Initialize Fabric.js canvas
  useEffect(() => {
    if (canvasRef.current) {
      const fabricCanvas = new fabric.Canvas(canvasRef.current, {
        width: currentFormat.canvasWidth,
        height: currentFormat.canvasHeight,
        backgroundColor: '#f1f5f9'
      })

      // Enable object controls for dragging and resizing
      fabricCanvas.on('object:added', (e) => {
        const obj = e.target
        obj.set({
          cornerColor: '#3b82f6',
          cornerSize: 12,
          transparentCorners: false,
          borderColor: '#3b82f6',
          borderScaleFactor: 2
        })
      })

      // Handle text editing and update slides data
      fabricCanvas.on('text:changed', (e) => {
        const textObj = e.target
        if (textObj.slideIndex !== undefined && onSlidesUpdate) {
          // Find which slide this text belongs to and update it
          const updatedSlides = [...carouselSlides]
          if (textObj.textType === 'title') {
            updatedSlides[textObj.slideIndex].title = textObj.text
          } else if (textObj.textType === 'content') {
            updatedSlides[textObj.slideIndex].content = textObj.text
          }
          onSlidesUpdate(updatedSlides)
        }
      })

      // Handle object selection for cards
      fabricCanvas.on('selection:created', (e) => {
        const activeObject = e.selected[0]
        if (activeObject && activeObject.type === 'group' && activeObject.cardData) {
          setSelectedCard(activeObject.cardData)
        }
      })

      fabricCanvas.on('selection:updated', (e) => {
        const activeObject = e.selected[0]
        if (activeObject && activeObject.type === 'group' && activeObject.cardData) {
          setSelectedCard(activeObject.cardData)
        } else {
          setSelectedCard(null)
        }
      })

      fabricCanvas.on('selection:cleared', () => {
        setSelectedCard(null)
      })

      setCanvas(fabricCanvas)

      // Cleanup function
      return () => {
        fabricCanvas.dispose()
      }
    }
  }, [currentFormat.canvasWidth, currentFormat.canvasHeight])

  // Handle format changes for existing canvas
  useEffect(() => {
    if (canvas && currentFormat) {
      canvas.setDimensions({
        width: currentFormat.canvasWidth,
        height: currentFormat.canvasHeight
      })
      canvas.renderAll()
    }
  }, [canvas, currentFormat])

  // Function to add image to canvas
  const addImageToCanvas = (imageUrl, x = 100, y = 100) => {
    if (!canvas) return

    fabric.Image.fromURL(imageUrl, (img) => {
      // Scale image to fit nicely in the canvas
      const maxWidth = 200
      const maxHeight = 200
      const scale = Math.min(maxWidth / img.width, maxHeight / img.height)
      
      img.set({
        left: x,
        top: y,
        scaleX: scale,
        scaleY: scale,
        crossOrigin: 'anonymous'
      })

      canvas.add(img)
      canvas.setActiveObject(img)
      canvas.renderAll()
    }, { crossOrigin: 'anonymous' })
  }

  // Handle drag and drop events
  const handleDragOver = (e) => {
    e.preventDefault()
    e.dataTransfer.dropEffect = 'copy'
  }

  const handleDrop = (e) => {
    e.preventDefault()
    
    try {
      const data = JSON.parse(e.dataTransfer.getData('application/json'))
      
      if (data.type === 'image' && data.asset) {
        // Get drop position relative to canvas
        const canvasElement = canvasRef.current
        const rect = canvasElement.getBoundingClientRect()
        const x = e.clientX - rect.left
        const y = e.clientY - rect.top
        
        // Add image to canvas at drop position
        const imageUrl = `http://localhost:8000/${data.asset.file_path}`
        addImageToCanvas(imageUrl, x, y)
      }
    } catch (error) {
      console.error('Error handling dropped image:', error)
    }
  }

  // Function to create a single carousel card
  const createCarouselCard = (slide, index, x, y) => {
    if (!canvas) return

    const cardWidth = currentFormat.cardWidth
    const cardHeight = currentFormat.cardHeight
    const padding = Math.max(20, cardWidth * 0.05) // Dynamic padding based on card size

    // Calculate responsive sizing based on card dimensions
    const badgeSize = Math.max(15, cardWidth * 0.04)
    const badgeOffset = Math.max(40, cardWidth * 0.08)
    const titleFontSize = Math.max(18, cardWidth * 0.04)
    const contentFontSize = Math.max(14, cardWidth * 0.03)
    const labelFontSize = Math.max(10, cardWidth * 0.02)

    // Apply branding styles or use defaults
    const cardBackground = brandingStyles?.backgroundColor || '#ffffff'
    const primaryColor = brandingStyles?.primaryColor || '#3b82f6'
    const titleColor = brandingStyles?.titleColor || '#1f2937'
    const contentColor = brandingStyles?.contentColor || '#4b5563'
    const fontFamily = brandingStyles?.fontFamily || 'Arial'

    // Create card background
    const cardRect = new fabric.Rect({
      left: x,
      top: y,
      width: cardWidth,
      height: cardHeight,
      fill: cardBackground,
      stroke: brandingStyles?.secondaryColor || '#e2e8f0',
      strokeWidth: 2,
      rx: 16,
      ry: 16,
      shadow: new fabric.Shadow({
        color: 'rgba(0, 0, 0, 0.1)',
        blur: 15,
        offsetX: 0,
        offsetY: 8
      }),
      selectable: false
    })

    // Create slide number badge
    const slideNumber = new fabric.Circle({
      left: x + cardWidth - badgeOffset,
      top: y + padding,
      radius: badgeSize,
      fill: primaryColor,
      selectable: false
    })

    const slideNumberText = new fabric.Text(`${index + 1}`, {
      left: x + cardWidth - badgeOffset,
      top: y + padding,
      fontSize: Math.max(12, badgeSize * 0.8),
      fill: '#ffffff',
      fontFamily: fontFamily,
      fontWeight: 'bold',
      textAlign: 'center',
      originX: 'center',
      originY: 'center',
      selectable: false
    })

    // Calculate dynamic positioning for content areas
    const titleHeight = Math.max(60, cardHeight * 0.15)
    const contentTop = y + titleHeight + padding * 1.5
    const contentHeight = cardHeight - titleHeight - (padding * 4) - 35 // Reserve space for label

    // Create title text box
    const titleText = new fabric.Textbox(slide.title || 'Untitled', {
      left: x + padding,
      top: y + padding,
      width: cardWidth - (padding * 2),
      fontSize: titleFontSize,
      fill: titleColor,
      fontFamily: fontFamily,
      fontWeight: 'bold',
      textAlign: 'left',
      backgroundColor: 'rgba(255, 255, 255, 0.9)',
      padding: Math.max(8, padding * 0.4),
      cornerStyle: 'circle',
      borderColor: primaryColor,
      editingBorderColor: '#ef4444',
      slideIndex: index,
      textType: 'title'
    })

    // Create content text box
    const contentText = new fabric.Textbox(slide.content || 'Add your content here...', {
      left: x + padding,
      top: contentTop,
      width: cardWidth - (padding * 2),
      height: contentHeight,
      fontSize: contentFontSize,
      fill: contentColor,
      fontFamily: fontFamily,
      textAlign: 'left',
      backgroundColor: 'rgba(255, 255, 255, 0.9)',
      padding: Math.max(12, padding * 0.6),
      cornerStyle: 'circle',
      borderColor: primaryColor,
      editingBorderColor: '#ef4444',
      slideIndex: index,
      textType: 'content'
    })

    // Create card type label
    const cardLabel = new fabric.Text('CAROUSEL SLIDE', {
      left: x + padding,
      top: y + cardHeight - (padding + 20),
      fontSize: labelFontSize,
      fill: '#9ca3af',
      fontFamily: 'Arial',
      fontWeight: 'bold',
      selectable: false
    })

    // Group all card elements together
    const cardGroup = new fabric.Group([
      cardRect, 
      slideNumber, 
      slideNumberText, 
      titleText, 
      contentText, 
      cardLabel
    ], {
      left: x,
      top: y,
      selectable: true,
      hasControls: true,
      lockScalingX: true,
      lockScalingY: true,
      cornerSize: 0, // Hide resize handles to prevent scaling
      cardData: {
        slide: slide,
        index: index,
        title: slide.title,
        content: slide.content
      }
    })

    canvas.add(cardGroup)
    return cardGroup
  }

  // Function to generate all carousel cards automatically
  const generateCarouselCards = () => {
    if (!canvas || !carouselSlides.length) return

    // Clear existing canvas
    canvas.clear()
    
    // Apply branding to canvas background or use default
    const canvasBackground = brandingStyles?.backgroundColor ? 
      `${brandingStyles.backgroundColor}20` : '#f1f5f9' // Add transparency to background color
    canvas.backgroundColor = canvasBackground

    // Calculate dynamic grid layout based on format
    const cardWidth = currentFormat.cardWidth
    const cardHeight = currentFormat.cardHeight
    const canvasWidth = currentFormat.canvasWidth
    const canvasHeight = currentFormat.canvasHeight
    
    // For social media formats, use single card layout centered
    const isSocialMediaFormat = cardWidth === cardHeight || cardHeight > cardWidth
    if (isSocialMediaFormat) {
      // Single card centered layout for social media formats
      const x = (canvasWidth - cardWidth) / 2
      const y = (canvasHeight - cardHeight) / 2
      
      // Only show the first slide for social media formats
      if (carouselSlides.length > 0) {
        createCarouselCard(carouselSlides[0], 0, x, y)
      }
    } else {
      // Multi-card grid layout for default format
      const cardSpacing = Math.max(40, cardWidth * 0.125)
      const startX = Math.max(50, cardSpacing)
      const startY = Math.max(50, cardSpacing)
      
      // Calculate how many cards fit per row
      const availableWidth = canvasWidth - (startX * 2)
      const cardsPerRow = Math.max(1, Math.floor(availableWidth / (cardWidth + cardSpacing)))

      carouselSlides.forEach((slide, index) => {
        const row = Math.floor(index / cardsPerRow)
        const col = index % cardsPerRow
        
        const x = startX + (col * (cardWidth + cardSpacing))
        const y = startY + (row * (cardHeight + cardSpacing))
        
        createCarouselCard(slide, index, x, y)
      })
    }

    canvas.renderAll()
  }

  // Automatically generate cards when slides change
  useEffect(() => {
    if (canvas && carouselSlides.length > 0) {
      generateCarouselCards()
    }
  }, [canvas, carouselSlides])

  // Regenerate cards when branding styles change
  useEffect(() => {
    if (canvas && carouselSlides.length > 0) {
      generateCarouselCards()
    }
  }, [brandingStyles])

  // Function to add a blank card
  const addBlankCard = () => {
    if (!canvas || !onSlidesUpdate) return

    const newSlide = {
      title: 'New Slide Title',
      content: 'Add your content here...'
    }

    const updatedSlides = [...carouselSlides, newSlide]
    onSlidesUpdate(updatedSlides)
  }

  // Function to clear all cards
  const clearCanvas = () => {
    if (!canvas) return
    canvas.clear()
    
    // Apply branding to canvas background when clearing
    const canvasBackground = brandingStyles?.backgroundColor ? 
      `${brandingStyles.backgroundColor}20` : '#f1f5f9'
    canvas.backgroundColor = canvasBackground
    
    canvas.renderAll()
  }

  // Function to delete selected object
  const deleteSelected = () => {
    if (!canvas) return
    const activeObject = canvas.getActiveObject()
    if (activeObject) {
      canvas.remove(activeObject)
      canvas.renderAll()
    }
  }

  // Function to export canvas as image
  const exportCanvas = () => {
    if (!canvas) return
    
    const dataURL = canvas.toDataURL({
      format: 'png',
      quality: 1,
      multiplier: 2
    })
    
    // Create download link
    const link = document.createElement('a')
    link.download = 'carousel-design.png'
    link.href = dataURL
    link.click()
  }

  // Function to export each card as individual PNG files
  const exportIndividualCards = async () => {
    if (!canvas || !carouselSlides.length) return

    const cardWidth = 320
    const cardHeight = 400
    const highResMultiplier = 3 // 3x resolution for high quality

    for (let index = 0; index < carouselSlides.length; index++) {
      const slide = carouselSlides[index]
      
      // Create temporary high-resolution canvas for this card
      const tempCanvas = new fabric.Canvas(null, {
        width: cardWidth * highResMultiplier,
        height: cardHeight * highResMultiplier,
        backgroundColor: '#f1f5f9'
      })

      // Apply branding styles or use defaults
      const cardBackground = brandingStyles?.backgroundColor || '#ffffff'
      const primaryColor = brandingStyles?.primaryColor || '#3b82f6'
      const titleColor = brandingStyles?.titleColor || '#1f2937'
      const contentColor = brandingStyles?.contentColor || '#4b5563'
      const fontFamily = brandingStyles?.fontFamily || 'Arial'
      const padding = 20 * highResMultiplier

      // Create card background
      const cardRect = new fabric.Rect({
        left: 0,
        top: 0,
        width: cardWidth * highResMultiplier,
        height: cardHeight * highResMultiplier,
        fill: cardBackground,
        stroke: brandingStyles?.secondaryColor || '#e2e8f0',
        strokeWidth: 2 * highResMultiplier,
        rx: 16 * highResMultiplier,
        ry: 16 * highResMultiplier,
        shadow: new fabric.Shadow({
          color: 'rgba(0, 0, 0, 0.1)',
          blur: 15 * highResMultiplier,
          offsetX: 0,
          offsetY: 8 * highResMultiplier
        }),
        selectable: false
      })

      // Create slide number badge
      const slideNumber = new fabric.Circle({
        left: (cardWidth - 40) * highResMultiplier,
        top: 15 * highResMultiplier,
        radius: 15 * highResMultiplier,
        fill: primaryColor,
        selectable: false
      })

      const slideNumberText = new fabric.Text(`${index + 1}`, {
        left: (cardWidth - 40) * highResMultiplier,
        top: 15 * highResMultiplier,
        fontSize: 12 * highResMultiplier,
        fill: '#ffffff',
        fontFamily: fontFamily,
        fontWeight: 'bold',
        textAlign: 'center',
        originX: 'center',
        originY: 'center',
        selectable: false
      })

      // Create title text
      const titleText = new fabric.Textbox(slide.title || 'Untitled', {
        left: padding,
        top: padding,
        width: (cardWidth - (40)) * highResMultiplier,
        fontSize: 18 * highResMultiplier,
        fill: titleColor,
        fontFamily: fontFamily,
        fontWeight: 'bold',
        textAlign: 'left',
        selectable: false
      })

      // Create content text
      const contentText = new fabric.Textbox(slide.content || 'Add your content here...', {
        left: padding,
        top: 80 * highResMultiplier,
        width: (cardWidth - (40)) * highResMultiplier,
        height: (cardHeight - 120) * highResMultiplier,
        fontSize: 14 * highResMultiplier,
        fill: contentColor,
        fontFamily: fontFamily,
        textAlign: 'left',
        selectable: false
      })

      // Create card type label
      const cardLabel = new fabric.Text('CAROUSEL SLIDE', {
        left: padding,
        top: (cardHeight - 35) * highResMultiplier,
        fontSize: 10 * highResMultiplier,
        fill: '#9ca3af',
        fontFamily: fontFamily,
        fontWeight: 'bold',
        selectable: false
      })

      // Add all elements to temporary canvas
      tempCanvas.add(cardRect)
      tempCanvas.add(slideNumber)
      tempCanvas.add(slideNumberText)
      tempCanvas.add(titleText)
      tempCanvas.add(contentText)
      tempCanvas.add(cardLabel)

      // Render and export
      await new Promise(resolve => {
        tempCanvas.renderAll()
        
        // Wait a bit for rendering to complete
        setTimeout(() => {
          const dataURL = tempCanvas.toDataURL({
            format: 'png',
            quality: 1,
            multiplier: 1 // Already high res from canvas size
          })
          
          // Create download link
          const link = document.createElement('a')
          const slideTitle = slide.title.replace(/[^a-z0-9]/gi, '_').toLowerCase()
          link.download = `carousel_slide_${index + 1}_${slideTitle}.png`
          link.href = dataURL
          link.click()
          
          // Clean up
          tempCanvas.dispose()
          resolve()
        }, 100)
      })

      // Small delay between downloads to prevent browser blocking
      await new Promise(resolve => setTimeout(resolve, 200))
    }
  }

  // Function to export cards as images (PNG or JPG)
  const exportAsImages = async (format = 'png') => {
    if (!canvas || !carouselSlides.length) return

    const cardWidth = 320
    const cardHeight = 400
    const highResMultiplier = 3 // 3x resolution for high quality

    for (let index = 0; index < carouselSlides.length; index++) {
      const slide = carouselSlides[index]
      
      // Create temporary high-resolution canvas for this card
      const tempCanvas = new fabric.Canvas(null, {
        width: cardWidth * highResMultiplier,
        height: cardHeight * highResMultiplier,
        backgroundColor: '#f1f5f9'
      })

      // Apply branding styles or use defaults
      const cardBackground = brandingStyles?.backgroundColor || '#ffffff'
      const primaryColor = brandingStyles?.primaryColor || '#3b82f6'
      const titleColor = brandingStyles?.titleColor || '#1f2937'
      const contentColor = brandingStyles?.contentColor || '#4b5563'
      const fontFamily = brandingStyles?.fontFamily || 'Arial'
      const padding = 20 * highResMultiplier

      // Create card background
      const cardRect = new fabric.Rect({
        left: 0,
        top: 0,
        width: cardWidth * highResMultiplier,
        height: cardHeight * highResMultiplier,
        fill: cardBackground,
        stroke: brandingStyles?.secondaryColor || '#e2e8f0',
        strokeWidth: 2 * highResMultiplier,
        rx: 16 * highResMultiplier,
        ry: 16 * highResMultiplier,
        shadow: new fabric.Shadow({
          color: 'rgba(0, 0, 0, 0.1)',
          blur: 10 * highResMultiplier,
          offsetX: 0,
          offsetY: 4 * highResMultiplier
        }),
        selectable: false
      })

      // Create slide number circle
      const slideNumber = new fabric.Circle({
        left: (cardWidth - 60) * highResMultiplier,
        top: 20 * highResMultiplier,
        radius: 20 * highResMultiplier,
        fill: primaryColor,
        selectable: false
      })

      // Create slide number text
      const slideNumberText = new fabric.Text((index + 1).toString(), {
        left: (cardWidth - 40) * highResMultiplier,
        top: 30 * highResMultiplier,
        fontSize: 16 * highResMultiplier,
        fill: '#ffffff',
        fontFamily: fontFamily,
        fontWeight: 'bold',
        originX: 'center',
        originY: 'center',
        selectable: false
      })

      // Create title text
      const titleText = new fabric.Textbox(slide.title || 'Slide Title', {
        left: padding,
        top: 20 * highResMultiplier,
        width: (cardWidth - (40)) * highResMultiplier,
        fontSize: 18 * highResMultiplier,
        fill: titleColor,
        fontFamily: fontFamily,
        fontWeight: 'bold',
        textAlign: 'left',
        selectable: false
      })

      // Create content text
      const contentText = new fabric.Textbox(slide.content || 'Add your content here...', {
        left: padding,
        top: 80 * highResMultiplier,
        width: (cardWidth - (40)) * highResMultiplier,
        height: (cardHeight - 120) * highResMultiplier,
        fontSize: 14 * highResMultiplier,
        fill: contentColor,
        fontFamily: fontFamily,
        textAlign: 'left',
        selectable: false
      })

      // Create card type label
      const cardLabel = new fabric.Text('CAROUSEL SLIDE', {
        left: padding,
        top: (cardHeight - 35) * highResMultiplier,
        fontSize: 10 * highResMultiplier,
        fill: '#9ca3af',
        fontFamily: fontFamily,
        fontWeight: 'bold',
        selectable: false
      })

      // Add all elements to temporary canvas
      tempCanvas.add(cardRect)
      tempCanvas.add(slideNumber)
      tempCanvas.add(slideNumberText)
      tempCanvas.add(titleText)
      tempCanvas.add(contentText)
      tempCanvas.add(cardLabel)

      // Render and export
      await new Promise(resolve => {
        tempCanvas.renderAll()
        
        // Wait a bit for rendering to complete
        setTimeout(() => {
          const dataURL = tempCanvas.toDataURL({
            format: format,
            quality: format === 'jpeg' ? 0.9 : 1,
            multiplier: 1 // Already high res from canvas size
          })
          
          // Create download link
          const link = document.createElement('a')
          const slideTitle = slide.title.replace(/[^a-z0-9]/gi, '_').toLowerCase()
          const fileExtension = format === 'jpeg' ? 'jpg' : format
          link.download = `carousel_slide_${index + 1}_${slideTitle}.${fileExtension}`
          link.href = dataURL
          link.click()
          
          // Clean up
          tempCanvas.dispose()
          resolve()
        }, 100)
      })

      // Small delay between downloads to prevent browser blocking
      await new Promise(resolve => setTimeout(resolve, 200))
    }
  }

  // Function to export cards as PDF
  const exportAsPDF = async () => {
    if (!canvas || !carouselSlides.length) return

    const jsPDF = (await import('jspdf')).default
    
    const cardWidth = 210 // A4 width in mm
    const cardHeight = 297 // A4 height in mm
    
    const pdf = new jsPDF({
      orientation: 'portrait',
      unit: 'mm',
      format: 'a4'
    })

    for (let index = 0; index < carouselSlides.length; index++) {
      const slide = carouselSlides[index]
      
      if (index > 0) {
        pdf.addPage()
      }

      // Apply branding styles or use defaults
      const primaryColor = brandingStyles?.primaryColor || '#3b82f6'
      const titleColor = brandingStyles?.titleColor || '#1f2937'
      const contentColor = brandingStyles?.contentColor || '#4b5563'
      
      // Convert hex colors to RGB
      const hexToRgb = (hex) => {
        const result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex)
        return result ? {
          r: parseInt(result[1], 16),
          g: parseInt(result[2], 16),
          b: parseInt(result[3], 16)
        } : { r: 0, g: 0, b: 0 }
      }

      const primaryRgb = hexToRgb(primaryColor)
      const titleRgb = hexToRgb(titleColor)
      const contentRgb = hexToRgb(contentColor)

      // Set background color
      if (brandingStyles?.backgroundColor) {
        const bgRgb = hexToRgb(brandingStyles.backgroundColor)
        pdf.setFillColor(bgRgb.r, bgRgb.g, bgRgb.b)
        pdf.rect(0, 0, cardWidth, cardHeight, 'F')
      }

      // Add slide number circle
      pdf.setFillColor(primaryRgb.r, primaryRgb.g, primaryRgb.b)
      pdf.circle(cardWidth - 20, 20, 8, 'F')
      
      // Add slide number text
      pdf.setTextColor(255, 255, 255)
      pdf.setFontSize(12)
      pdf.text((index + 1).toString(), cardWidth - 20, 25, { align: 'center' })

      // Add title
      pdf.setTextColor(titleRgb.r, titleRgb.g, titleRgb.b)
      pdf.setFontSize(18)
      pdf.setFont(undefined, 'bold')
      const titleLines = pdf.splitTextToSize(slide.title || 'Slide Title', cardWidth - 40)
      pdf.text(titleLines, 20, 30)

      // Add content
      pdf.setTextColor(contentRgb.r, contentRgb.g, contentRgb.b)
      pdf.setFontSize(12)
      pdf.setFont(undefined, 'normal')
      const contentLines = pdf.splitTextToSize(slide.content || 'Add your content here...', cardWidth - 40)
      pdf.text(contentLines, 20, 60)

      // Add footer label
      pdf.setTextColor(150, 150, 150)
      pdf.setFontSize(8)
      pdf.text('CAROUSEL SLIDE', 20, cardHeight - 20)
    }

    // Download PDF
    pdf.save('carousel-slides.pdf')
  }

  // Function to export as MP4 video (placeholder for now)
  const exportAsVideo = async () => {
    alert('Video export functionality coming soon! This will use Remotion to create animated videos from your carousel slides.')
  }

  // Function to generate background for selected card
  const generateBackground = async () => {
    if (!selectedCard || !canvas) return

    setIsGeneratingBackground(true)
    try {
      // Combine title and content for image generation prompt
      const textContent = `${selectedCard.title}: ${selectedCard.content}`
      
      const response = await fetch('http://localhost:8000/api/generate/background', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          text_content: textContent
        })
      })

      if (!response.ok) {
        throw new Error('Failed to generate background')
      }

      const data = await response.json()
      
      if (data.image_url) {
        // Find the selected card object in the canvas
        const activeObject = canvas.getActiveObject()
        if (activeObject && activeObject.type === 'group' && activeObject.cardData) {
          // Load the generated image and set it as background
          fabric.Image.fromURL(data.image_url, (img) => {
            // Scale the image to fit the card
            const cardRect = activeObject.getObjects()[0] // First object should be the card background rect
            const scaleX = cardRect.width / img.width
            const scaleY = cardRect.height / img.height
            const scale = Math.max(scaleX, scaleY) // Cover the entire card
            
            img.set({
              scaleX: scale,
              scaleY: scale,
              left: cardRect.left,
              top: cardRect.top,
              originX: 'left',
              originY: 'top'
            })

            // Update the card background with the image
            cardRect.set({
              fill: new fabric.Pattern({
                source: img.getElement(),
                repeat: 'no-repeat'
              })
            })

            canvas.renderAll()
          }, { crossOrigin: 'anonymous' })
        }
      }
    } catch (error) {
      console.error('Error generating background:', error)
      alert('Failed to generate background. Please try again.')
    } finally {
      setIsGeneratingBackground(false)
    }
  }

  return (
    <div className="w-full">
      {/* Control Panel */}
      <div className="mb-6 p-4 bg-white rounded-lg shadow-sm border border-gray-200">
        <h3 className="text-lg font-semibold mb-4 text-gray-700">Canvas Tools</h3>
        <div className="flex flex-wrap gap-3">
          <button
            onClick={generateCarouselCards}
            disabled={carouselSlides.length === 0}
            className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            data-testid="button-generate-cards"
          >
            🎨 Generate Cards
          </button>
          
          <button
            onClick={addBlankCard}
            className="px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 transition-colors"
            data-testid="button-add-blank-card"
          >
            ➕ Add Blank Card
          </button>
          
          <button
            onClick={deleteSelected}
            className="px-4 py-2 bg-red-500 text-white rounded-lg hover:bg-red-600 transition-colors"
            data-testid="button-delete-selected"
          >
            🗑️ Delete Selected
          </button>
          
          <button
            onClick={clearCanvas}
            className="px-4 py-2 bg-gray-500 text-white rounded-lg hover:bg-gray-600 transition-colors"
            data-testid="button-clear-canvas"
          >
            🧹 Clear Canvas
          </button>

          <button
            onClick={exportCanvas}
            disabled={carouselSlides.length === 0}
            className="px-4 py-2 bg-purple-500 text-white rounded-lg hover:bg-purple-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            data-testid="button-export-canvas"
          >
            📤 Export PNG
          </button>

          {brandingStyles && (
            <button
              onClick={generateCarouselCards}
              disabled={carouselSlides.length === 0}
              className="px-4 py-2 bg-orange-500 text-white rounded-lg hover:bg-orange-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              data-testid="button-apply-branding"
            >
              🎨 Apply Branding
            </button>
          )}

          <button
            onClick={generateBackground}
            disabled={!selectedCard || isGeneratingBackground}
            className="px-4 py-2 bg-indigo-500 text-white rounded-lg hover:bg-indigo-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            data-testid="button-generate-background"
          >
            {isGeneratingBackground ? '🔄 Generating...' : '🖼️ Generate Background'}
          </button>
        </div>
      </div>

      {/* Instructions */}
      <div className="mb-4 p-3 bg-blue-50 border border-blue-200 rounded-lg">
        <p className="text-blue-800 text-sm">
          <strong>Instructions:</strong> Cards are automatically generated from your carousel data. 
          Click on title or content areas to edit text. Drag cards to rearrange them. 
          Double-click text boxes to edit content directly. 
          <strong>Drag images from the Assets tab</strong> directly onto the canvas to add them to your design.
        </p>
      </div>

      {/* Canvas Container */}
      <div 
        className="border border-gray-300 rounded-lg overflow-hidden shadow-lg bg-white"
        onDragOver={handleDragOver}
        onDrop={handleDrop}
        data-testid="canvas-container"
      >
        <canvas
          ref={canvasRef}
          data-testid="carousel-canvas"
          className="block"
        />
      </div>

      {/* Canvas Info */}
      <div className="mt-4 text-sm text-gray-600 text-center">
        Canvas Size: {currentFormat.canvasWidth} × {currentFormat.canvasHeight} pixels | Card Size: {currentFormat.cardWidth} × {currentFormat.cardHeight} pixels | {carouselSlides.length} cards loaded
        {brandingStyles && (
          <div className="mt-2 text-xs">
            🎨 Branding applied: {brandingStyles.fontFamily} font, {brandingStyles.primaryColor} primary color
          </div>
        )}
      </div>

      {/* Empty State */}
      {carouselSlides.length === 0 && (
        <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
          <div className="text-center max-w-md">
            <div className="text-6xl mb-4 opacity-30">🎨</div>
            <h3 className="text-xl font-semibold text-gray-600 mb-2">
              Generate Carousel First
            </h3>
            <p className="text-gray-500">
              Create carousel content using the sidebar controls, then cards will automatically appear here.
            </p>
          </div>
        </div>
      )}
    </div>
  )
})

CarouselCanvas.displayName = 'CarouselCanvas'

export default CarouselCanvas