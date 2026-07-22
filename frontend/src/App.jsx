import React, { useEffect, useState } from 'react'
import { Routes, Route } from 'react-router-dom'
import Home from './pages/Home'
import Result from './pages/Result'
import SavedFiles from './pages/SavedFiles'
import Navbar from './components/Navbar'

const availableThemes = ['light', 'dark', 'ocean']

function App() {
  const [theme, setTheme] = useState('light')

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme)
  }, [theme])

  const toggleTheme = () => {
    const currentIndex = availableThemes.indexOf(theme)
    const nextTheme = availableThemes[(currentIndex + 1) % availableThemes.length]
    setTheme(nextTheme)
  }

  return (
    <div className="app">
      <Navbar theme={theme} onThemeChange={toggleTheme} />
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/result" element={<Result />} />
          <Route path="/saved-files" element={<SavedFiles />} />
      </Routes>
    </div>
  )
}

export default App
