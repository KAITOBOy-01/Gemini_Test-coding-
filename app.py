import streamlit as st
import pandas as pd

# --- Page Config ---
# Set page config at the very top
st.set_page_config(
    layout="wide",
    page_title="MRU Simulator",
    page_icon="🧠"
)

# --- Algorithm Function ---
# (This logic is the same as before)
def mru_algorithm(page_string, frame_count):
    """
    Executes the MRU page replacement algorithm.
    
    Returns:
    - page_faults (int): Total number of page faults.
    - fault_rate (float): The page fault rate as a percentage.
    - steps (list): A list of dictionaries detailing each step.
    """
    frames = [-1] * frame_count
    recent_order = [] 
    page_faults = 0
    steps_log = []
    
    # Use '·' for empty slots for a cleaner look
    empty_slot_char = '·'
    
    # Initialize frames for display
    display_frames = [empty_slot_char] * frame_count

    for page in page_string:
        hit = True
        
        if page in frames:
            # HIT
            recent_order.remove(page)
            recent_order.append(page)
            
        else:
            # FAULT
            hit = False
            page_faults += 1
            
            if -1 in frames:
                # Case 1: Frames are not full
                empty_index = frames.index(-1)
                frames[empty_index] = page
                display_frames[empty_index] = page
                
            else:
                # Case 2: Frames are full (Evict MRU)
                page_to_evict = recent_order[-1] # Get MRU page
                evict_index = frames.index(page_to_evict)
                
                # Replace in frames and display_frames
                frames[evict_index] = page
                display_frames[evict_index] = page
                
                recent_order.remove(page_to_evict)
            
            recent_order.append(page)
        
        # Log the current step
        steps_log.append({
            "Page": f"**{page}**",
            "Status": "✅ Hit" if hit else "❌ Fault",
            "Memory Frames": ' | '.join(map(str, display_frames)),
            "MRU (Last)": ' $\to$ '.join(map(str, recent_order))
        })
        
    total_pages = len(page_string)
    fault_rate = (page_faults / total_pages) * 100 if total_pages > 0 else 0
    
    return page_faults, fault_rate, steps_log

# --- Helper Functions for Parsing ---
def parse_input_file(file):
    try:
        if file.name.endswith('.csv'):
            df = pd.read_csv(file, header=None)
        else:
            df = pd.read_excel(file, header=None)
        
        page_list = df.values.flatten()
        page_list = [int(p) for p in page_list if pd.notna(p) and str(p).replace('.', '', 1).isdigit()]
        
        if not page_list:
            st.error("File is empty or contains no valid numbers.")
            return None
        return page_list
        
    except Exception as e:
        st.error(f"Error parsing file: {e}")
        return None

def parse_text_input(text):
    try:
        page_list = [int(p.strip()) for p in text.split(',') if p.strip()]
        if not page_list:
            st.error("Please enter a valid, comma-separated list of numbers.")
            return None
        return page_list
    except ValueError:
        st.error("Invalid input. Please enter only comma-separated numbers.")
        return None

# --- Streamlit UI ---

st.title("🧠 Most Recently Used (MRU) Page Replacement Simulator")
st.markdown("This tool simulates the MRU algorithm, calculates page fault rates for different frame sizes, and shows a detailed step-by-step process.")

# --- Sidebar for Inputs ---
with st.sidebar:
    st.header("⚙️ Configuration")
    
    st.subheader("1. Provide Page String")
    input_method = st.radio("Input Method:", ("Manual Entry", "File Upload"), horizontal=True)
    
    page_string = None
    
    if input_method == "File Upload":
        uploaded_file = st.file_uploader(
            "Upload a .csv or .xlsx file",
            type=["csv", "xlsx", "xls"],
            label_visibility="collapsed"
        )
        st.caption("File should contain numbers in a single row or column.")
        if uploaded_file:
            page_string = parse_input_file(uploaded_file)
            
    else: # Manual Entry
        manual_input = st.text_input(
            "Enter pages (comma-separated):",
            "7,0,1,2,0,3,0,4,2,3,0,3,2,1,2,0,1,7,0,1"
        )
        if manual_input:
            page_string = parse_text_input(manual_input)

    # Enforce 20-page limit
    if page_string:
        if len(page_string) > 20:
            st.warning(f"Input too long ({len(page_string)} pages). Truncating to 20.")
            page_string = page_string[:20]
        st.success(f"Loaded {len(page_string)} pages.")

    st.subheader("2. Select Frame Range")
    st.markdown("The app will calculate rates for all frame sizes from 3 to 8.")
    
    # User selects frame number for the detailed view
    selected_frames = st.slider(
        "Select frame size for detailed view:",
        min_value=3,
        max_value=8,
        value=4  # Default value
    )

# --- Main Content Area ---
if not page_string:
    st.info("👋 Welcome! Please provide a page string in the sidebar to start the simulation.")
else:
    # --- 1. Current Page String ---
    with st.container(border=True):
        st.subheader("📄 Your Page Reference String")
        # Use st.code for a clean, monospace display
        st.code(f"[{', '.join(map(str, page_string))}]", language=None)
        st.caption(f"**Total Pages:** {len(page_string)}")

    st.markdown("---")

    # --- 2. Summary Dashboard ---
    st.subheader("📊 Page Fault Rate Dashboard")
    st.write("Comparing page fault rates for frame sizes 3 to 8.")
    
    cols = st.columns(6) # Create 6 columns for frames 3-8
    summary_data = []

    for i, f_count in enumerate(range(3, 9)): # 3, 4, 5, 6, 7, 8
        faults, rate, _ = mru_algorithm(page_string, f_count)
        
        # Store for table
        summary_data.append({
            "Frame Count": f_count,
            "Total Page Faults": faults,
            "Fault Rate": f"{rate:.2f}%"
        })
        
        # Display as a metric in its own column
        with cols[i]:
            st.metric(
                label=f"Frames: {f_count}",
                value=f"{rate:.2f}%",
                delta=f"{faults} Faults",
                delta_color="inverse" # Use gray for delta
            )
            
    # Optional summary table
    with st.expander("Show Summary as Table"):
        st.dataframe(
            pd.DataFrame(summary_data).set_index("Frame Count"),
            use_container_width=True
        )

    st.markdown("---")

    # --- 3. Detailed Simulation ---
    st.subheader(f"👣 Step-by-Step Simulation (Frames = {selected_frames})")
    
    with st.container(border=True):
        # Run algorithm for the user-selected frame size
        faults, rate, steps = mru_algorithm(page_string, selected_frames)
        
        # Display the key results for this specific case
        st.metric(
            label="Selected Case Fault Rate",
            value=f"{rate:.2f}%",
            delta=f"{faults} faults for {len(page_string)} pages"
        )
        
        # Display the detailed steps
        st.write("**Simulation Log:**")
        
        # Convert list of dicts to DataFrame for clean display
        steps_df = pd.DataFrame(steps)
        # Reorder columns for clarity
        steps_df = steps_df[["Page", "Status", "Memory Frames", "MRU (Last)"]]
        
        # Display the dataframe, rendering markdown (for bold page)
        st.dataframe(steps_df, use_container_width=True, hide_index=True)