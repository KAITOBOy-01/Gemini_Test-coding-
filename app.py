import streamlit as st
import pandas as pd
import numpy as np

def mru_algorithm(page_string, frame_count):
    """
    Executes the MRU page replacement algorithm.
    
    Returns:
    - page_faults (int): Total number of page faults.
    - fault_rate (float): The page fault rate as a percentage.
    - steps (list): A list of dictionaries detailing each step.
    """
    # Use -1 to represent an empty frame slot
    frames = [-1] * frame_count
    # This list tracks the order of use. The last item is the MRU.
    recent_order = [] 
    page_faults = 0
    steps_log = []

    for page in page_string:
        hit = True
        
        if page in frames:
            # HIT: Page is already in a frame.
            # Move it to the end of recent_order to mark it as MRU.
            recent_order.remove(page)
            recent_order.append(page)
            
        else:
            # FAULT: Page is not in a frame.
            hit = False
            page_faults += 1
            
            if -1 in frames:
                # Case 1: Frames are not full.
                # Find the first empty slot and place the page there.
                empty_index = frames.index(-1)
                frames[empty_index] = page
                
            else:
                # Case 2: Frames are full.
                # We must evict the Most Recently Used (MRU) page.
                page_to_evict = recent_order[-1] # Get MRU page (last item)
                
                # Find its index in the frames and replace it
                evict_index = frames.index(page_to_evict)
                frames[evict_index] = page
                
                # Remove the evicted page from recent_order
                recent_order.remove(page_to_evict)
            
            # Add the new page to recent_order as the new MRU page
            recent_order.append(page)
        
        # Log the current step for the detailed view
        steps_log.append({
            "Page Requested": page,
            "Frames (Memory)": str(list(frames)), # Use str for clean display
            "Recent Order (MRU is last)": str(list(recent_order)),
            "Status": "✅ Hit" if hit else "❌ Fault"
        })
        
    # Calculate final fault rate
    total_pages = len(page_string)
    fault_rate = (page_faults / total_pages) * 100 if total_pages > 0 else 0
    
    return page_faults, fault_rate, steps_log

def parse_input_file(file):
    """
    Parses the uploaded CSV or Excel file.
    Expects a single row or column of numbers.
    """
    try:
        if file.name.endswith('.csv'):
            df = pd.read_csv(file, header=None)
        else:
            df = pd.read_excel(file, header=None)
        
        # Flatten dataframe, drop any non-numeric values, and convert to int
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
    """
    Parses the comma-separated text input.
    """
    try:
        # Split by comma, strip whitespace, and convert to int
        page_list = [int(p.strip()) for p in text.split(',') if p.strip()]
        
        if not page_list:
            st.error("Please enter a valid, comma-separated list of numbers.")
            return None
            
        return page_list
        
    except ValueError:
        st.error("Invalid input. Please enter only comma-separated numbers.")
        return None

# --- Streamlit App UI ---

st.set_page_config(layout="wide")
st.title("👨‍💻 MRU (Most Recently Used) Page Replacement Algorithm")
st.write("This app simulates the MRU algorithm and calculates page fault rates. You can upload a file or enter a page string manually.")

# --- Sidebar for Inputs ---
st.sidebar.header("📥 Input Configuration")

# Input Method 1: File Upload
uploaded_file = st.sidebar.file_uploader(
    "Upload a CSV or Excel file",
    type=["csv", "xlsx", "xls"]
)
st.sidebar.markdown("*(File should contain numbers in a single row or column)*")

# Input Method 2: Manual Entry
manual_input = st.sidebar.text_input(
    "Or enter pages manually (comma-separated)",
    "7,0,1,2,0,3,0,4,2,3,0,3,2,1,2,0,1,7,0,1"
)

page_string = None
if uploaded_file:
    page_string = parse_input_file(uploaded_file)
elif manual_input:
    page_string = parse_text_input(manual_input)

# Enforce the 20-page limit
if page_string:
    if len(page_string) > 20:
        st.sidebar.warning(f"Input has {len(page_string)} pages. Truncating to the first 20.")
        page_string = page_string[:20]
    st.sidebar.success(f"Loaded {len(page_string)} pages.")


# --- Main Content Area ---

if page_string:
    st.header("📄 Page Reference String")
    st.info(f"**Using:** `{', '.join(map(str, page_string))}`")

    st.markdown("---")

    ## 📈 Summary: Page Fault Rate (All Cases)
    st.header("📈 Summary: Page Fault Rate (All Cases)")
    st.write("This table shows the page fault rate for each frame size from 3 to 8.")
    
    results_data = []
    # Loop from 3 to 8 (inclusive)
    for f_count in range(3, 9): 
        faults, rate, _ = mru_algorithm(page_string, f_count)
        results_data.append({
            "Frame Count": f_count,
            "Total Page Faults": faults,
            "Fault Rate (%)": f"{rate:.2f}%"
        })
        
    # Display summary table
    st.dataframe(
        pd.DataFrame(results_data).set_index("Frame Count"), 
        use_container_width=True
    )

    st.markdown("---")

    ## 👣 Detailed Step-by-Step Simulation
    st.header("👣 Detailed Step-by-Step Simulation")
    
    # User selects frame number from the allowed range
    selected_frames = st.slider(
        "Select Frame Number for Detailed View:",
        min_value=3,
        max_value=8,
        value=3  # Default value
    )
    
    st.write(f"Showing simulation for **{selected_frames} frames**:")
    
    # Run the algorithm for the selected frame size
    _, _, steps_df = mru_algorithm(page_string, selected_frames)
    
    # Display detailed steps in a dataframe
    st.dataframe(pd.DataFrame(steps_df), use_container_width=True)

else:
    st.info("Please upload a file or enter a page string in the sidebar to begin the simulation.")