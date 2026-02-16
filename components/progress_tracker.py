"""
Component 2: Progress Tracker
Shows agent execution in real-time with progress bar and logs.
"""
import streamlit as st
import time


class ProgressTracker:
    """Manages the progress display during agent execution."""
    
    def __init__(self):
        self.logs = []
        self.progress = 0
        self.status_text = None
        self.progress_bar = None
        self.log_container = None
        self.phase = "Initializing"
    
    def setup_ui(self):
        """Set up the progress tracking UI elements."""
        st.markdown("""
        <div style="text-align: center; padding: 0.5rem 0;">
            <h3 style="color: #667eea;">⚙️ Agent Pipeline Active</h3>
        </div>
        """, unsafe_allow_html=True)
        
        # Phase indicator
        self.phase_container = st.empty()
        
        # Progress bar
        self.progress_bar = st.progress(0)
        self.status_text = st.empty()
        
        # ETA display
        self.eta_container = st.empty()
        
        # Agent log pane
        st.markdown("##### 📋 Agent Activity Log")
        self.log_container = st.empty()
    
    def update_progress(self, value: int):
        """Update the progress bar value (0-100)."""
        self.progress = min(value, 100)
        if self.progress_bar:
            self.progress_bar.progress(self.progress / 100)
        
        # Update phase based on progress
        if value < 15:
            self.phase = "🔍 Initializing Research..."
        elif value < 35:
            self.phase = "📡 Fetching Market Data..."
        elif value < 55:
            self.phase = "📊 Analyzing Competitors..."
        elif value < 75:
            self.phase = "🧠 Processing Insights..."
        elif value < 95:
            self.phase = "📝 Generating Report..."
        else:
            self.phase = "✅ Complete!"
        
        if self.phase_container:
            self.phase_container.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #1e1b4b, #312e81);
                border-radius: 10px;
                padding: 1rem;
                text-align: center;
                border: 1px solid #4338ca;
                margin-bottom: 0.5rem;
            ">
                <span style="font-size: 1.2rem; color: #c7d2fe;">{self.phase}</span>
                <span style="font-size: 1rem; color: #818cf8; margin-left: 1rem;">{self.progress}%</span>
            </div>
            """, unsafe_allow_html=True)
        
        if self.status_text:
            self.status_text.text(f"Progress: {self.progress}%")
        
        # ETA estimation
        if self.eta_container and self.progress < 100:
            remaining = max(1, int((100 - self.progress) * 1.5))
            self.eta_container.markdown(f"⏱️ Estimated time remaining: **~{remaining} seconds**")
        elif self.eta_container:
            self.eta_container.markdown("⏱️ **Complete!**")
    
    def add_log(self, message: str):
        """Add a log message to the activity log."""
        timestamp = time.strftime("%H:%M:%S")
        self.logs.append(f"[{timestamp}] {message}")
        
        if self.log_container:
            log_text = "\n".join(self.logs[-20:])  # Show last 20 logs
            self.log_container.code(log_text, language="text")
    
    def complete(self):
        """Mark the progress as complete."""
        self.update_progress(100)
        self.add_log("🎉 All agents completed successfully!")
        if self.eta_container:
            self.eta_container.empty()
