import { Link, useNavigate } from 'react-router-dom'
import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { apiSignUp } from '../api'
import './AuthPage.css'

export default function SignupPage() {
  const navigate = useNavigate()
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await apiSignUp(email, password, name)
      navigate('/dashboard')
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Sign up failed'
      setError(message)
    } finally {
      setLoading(false)
    }
  }

  const containerVariants: import('framer-motion').Variants = {
    hidden: { opacity: 0, scale: 0.96 },
    visible: { 
      opacity: 1, 
      scale: 1,
      transition: { duration: 0.5, ease: [0.25, 1, 0.5, 1] as const, staggerChildren: 0.1 }
    }
  }

  const itemVariants: import('framer-motion').Variants = {
    hidden: { opacity: 0, y: 15 },
    visible: { opacity: 1, y: 0, transition: { duration: 0.4, ease: "easeOut" } }
  }

  return (
    <div className="auth-page">
      <motion.div 
        className="auth-card"
        variants={containerVariants}
        initial="hidden"
        animate="visible"
      >
        <motion.div variants={itemVariants}>
          <Link to="/" className="auth-logo">
            <motion.svg 
              width="24" height="24" viewBox="0 0 40 40" fill="none"
              whileHover={{ rotate: 15, scale: 1.1 }}
              transition={{ type: "spring", stiffness: 300 }}
            >
              <path d="M20 4L6 12v8l14 8 14-8v-8L20 4z" fill="#F59E0B" opacity="0.9"/>
              <path d="M6 20v8l14 8 14-8v-8l-14 8-14-8z" fill="#F59E0B" opacity="0.5"/>
              <circle cx="20" cy="16" r="4" fill="#fff" opacity="0.95"/>
              <circle cx="20" cy="16" r="2" fill="#D97706"/>
            </motion.svg>
            LAIS
          </Link>
        </motion.div>

        <motion.div variants={itemVariants}>
          <h1>Create your account</h1>
          <p>Start analyzing land investments for free</p>
        </motion.div>

        <AnimatePresence>
          {error && (
            <motion.div 
              initial={{ opacity: 0, height: 0, marginBottom: 0 }} 
              animate={{ opacity: 1, height: 'auto', marginBottom: 24 }} 
              exit={{ opacity: 0, height: 0, marginBottom: 0 }}
              className="auth-error"
            >
              {error}
            </motion.div>
          )}
        </AnimatePresence>

        <form onSubmit={handleSubmit}>
          <motion.div className="auth-field" variants={itemVariants}>
            <label>Full Name</label>
            <input 
              type="text" 
              placeholder="Your name" 
              value={name} 
              onChange={e => setName(e.target.value)} 
              required 
            />
          </motion.div>
          
          <motion.div className="auth-field" variants={itemVariants}>
            <label>Email</label>
            <input 
              type="email" 
              placeholder="you@example.com" 
              value={email} 
              onChange={e => setEmail(e.target.value)} 
              required 
            />
          </motion.div>
          
          <motion.div className="auth-field" variants={itemVariants}>
            <label>Password</label>
            <div className="auth-password-wrap">
              <input
                type={showPassword ? 'text' : 'password'}
                placeholder="Min 6 characters"
                value={password}
                onChange={e => setPassword(e.target.value)}
                required
                minLength={6}
              />
              <motion.button 
                type="button" 
                className="auth-eye" 
                onClick={() => setShowPassword(!showPassword)}
                whileHover={{ scale: 1.1 }}
                whileTap={{ scale: 0.95 }}
              >
                {showPassword ? (
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24M1 1l22 22"/></svg>
                ) : (
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
                )}
              </motion.button>
            </div>
          </motion.div>
          
          <motion.div variants={itemVariants}>
            <motion.button 
              type="submit" 
              className="btn btn-primary btn-lg btn-block" 
              disabled={loading}
              whileTap={{ scale: 0.98 }}
            >
              {loading ? 'Creating account...' : 'Create Account'}
            </motion.button>
          </motion.div>
        </form>
        
        <motion.p className="auth-footer" variants={itemVariants}>
          Already have an account? <Link to="/login">Sign in</Link>
        </motion.p>
      </motion.div>
    </div>
  )
}
