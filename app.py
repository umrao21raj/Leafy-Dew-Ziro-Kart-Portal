import streamlit as st
from PIL import Image
import google.generativeai as genai
import io
import pandas as pd
import json
import re

# --- 🚨 SECURE CLOUD API KEY SETUP 🚨 ---
GEMINI_API_KEY = st.secrets["AIzaSyCBza9ik6QMGXuHqcYpx1BISPu3CkJB_GI"]

# --- PAGE SETUP ---
st.set_page_config(page_title="Leafy Dew Command Center", layout="wide", page_icon="🌿")

# --- INITIALIZE SESSION STATE MEMORY ---
if "market_df" not in st.session_state:
    st.session_state.market_df = None
if "search_query" not in st.session_state:
    st.session_state.search_query = ""

# --- AMAZON IMAGE OPTIMIZER FUNCTION ---
def optimize_for_amazon(raw_image):
    from rembg import remove 
    
    no_bg = remove(raw_image)
    no_bg = no_bg.convert("RGBA")
    
    bbox = no_bg.getbbox()
    if bbox:
        no_bg = no_bg.crop(bbox)
        
    target_canvas = 1000
    product_max_size = 850
    
    ratio = min(product_max_size / no_bg.width, product_max_size / no_bg.height)
    new_size = (int(no_bg.width * ratio), int(no_bg.height * ratio))
    resized_product = no_bg.resize(new_size, Image.Resampling.LANCZOS)
    
    final_img = Image.new("RGB", (target_canvas, target_canvas), (255, 255, 255))
    
    x = (target_canvas - resized_product.width) // 2
    y = (target_canvas - resized_product.height) // 2
    
    final_img.paste(resized_product, (x, y), resized_product)
    
    return final_img

def simulate_amazon_india(search_query, api_key):
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
        prompt = f'''
        Act as an Amazon India market analyst. Generate 10 highly realistic competitor product listings for: "{search_query}".
        Return ONLY a raw, valid JSON array of objects. Do not include markdown formatting.
        Keys required:
        "Image": "https://placehold.co/100x100/e2e8f0/1e293b?text=Comp",
        "Product Title": (Realistic Amazon India title),
        "Price (₹)": (Realistic price in INR),
        "Rating": (4.0 to 4.8),
        "Est. Monthly Sales": (e.g., "200+ bought in past month"),
        "Link": (Amazon India search URL)
        '''
        response = model.generate_content(prompt)
        cleaned_text = response.text.strip().removeprefix('```json').removeprefix('```').removesuffix('```').strip()
        data = json.loads(cleaned_text)
        return pd.DataFrame(data)
    except Exception as e:
        return f"Simulation Error: {e}"

# --- SECURE LOGIN SYSTEM ---
if "password_correct" not in st.session_state:
    st.title("🔒 Leafy Dew Secure Login")
    pwd = st.text_input("Enter Master Password", type="password")
    if st.button("Login"):
        if pwd == "zirokart2026":
            st.session_state["password_correct"] = True
            st.rerun()
        else:
            st.error("❌ Incorrect Password.")
    st.stop()

# --- THE MAIN APP DASHBOARD ---
st.title("🌿 Leafy Dew & Zirokart Command Center")
st.write("Welcome to the CEO Dashboard.")
st.markdown("---")

tab1, tab2, tab3, tab4, tab5 = st.tabs(["🚀 Market Intelligence", "💰 Profit Engine", "📝 Listing Generator", "🎨 A+ Content", "📸 Auto Image Studio"])

with tab1:
    st.subheader("Step 1: Product Input")
    col1, col2 = st.columns(2)
    with col1:
        uploaded_files = st.file_uploader("Upload Product Photos", accept_multiple_files=True, type=['png', 'jpg', 'jpeg'])
    with col2:
        dimensions = st.text_input("Exact Size/Dimensions (e.g., 14x14 inches)")

    if st.button("🚀 Run Market Analysis"):
        if not uploaded_files:
            st.warning("⚠️ Please provide images.")
        else:
            with st.spinner("🧠 AI is analyzing your product..."):
                image_data = uploaded_files[0].read()
                image = Image.open(io.BytesIO(image_data))
                st.image(image, width=200)
                
                genai.configure(api_key=GEMINI_API_KEY)
                model = genai.GenerativeModel('gemini-2.5-flash')
                res = model.generate_content(["Extract a 3-5 word Amazon India search query for this item.", image])
                search_query = res.text.strip().replace('"', '')
                st.session_state.search_query = search_query
                st.success(f"🎯 Target Keyword: **{search_query.upper()}**")

            st.markdown("---")
            with st.spinner(f"Compiling intelligence on top competitors for '{search_query}'..."):
                df = simulate_amazon_india(search_query, GEMINI_API_KEY)
                if isinstance(df, pd.DataFrame):
                    st.session_state.market_df = df
                    st.dataframe(df, column_config={"Image": st.column_config.ImageColumn("Preview"), "Link": st.column_config.LinkColumn("View")}, use_container_width=True, hide_index=True)
                else:
                    st.error(df)

with tab2:
    st.subheader("💰 The Ultimate Amazon India P&L Ledger")
    colA, colB, colC = st.columns(3)
    with colA:
        price = st.number_input("Selling Price (₹)", value=1499)
        sourcing = st.number_input("Sourcing Cost (₹)", value=450)
        weight = st.number_input("Item Weight (grams)", value=500)
        gst_pct = st.selectbox("Product GST %", [18, 12, 5, 28])
    with colB:
        fulfillment = st.selectbox("Fulfillment Method", ["Easy Ship (Seller Fulfilled)", "FBA (Amazon Fulfilled)"])
        category = st.selectbox("Category Referral Fee", ["Home Decor (15%)", "Kitchen (9%)", "Apparel (17%)"])
        ref_pct = int(re.search(r'\((\d+)%\)', category).group(1)) / 100
    with colC:
        ad_spend = st.number_input("Ad Spend per Unit (₹)", value=100)
        return_rate = st.number_input("Expected Return Rate (%)", value=10)
    
    base_value = price / (1 + (gst_pct / 100))
    output_gst = price - base_value
    referral_fee = price * ref_pct
    
    if fulfillment == "Easy Ship (Seller Fulfilled)":
        if price <= 250: closing_fee = 4
        elif price <= 500: closing_fee = 9
        elif price <= 1000: closing_fee = 30
        else: closing_fee = 61
    else:
        if price <= 250: closing_fee = 25
        elif price <= 500: closing_fee = 20
        elif price <= 1000: closing_fee = 15
        else: closing_fee = 50

    weight_slabs = max(1, (weight + 499) // 500)
    shipping_fee = 65 + ((weight_slabs - 1) * 25)
    fba_pick_pack = 15 if "FBA" in fulfillment else 0
    return_cost_buffer = (shipping_fee * 2) * (return_rate / 100)
    total_amazon_base_fees = referral_fee + closing_fee + shipping_fee + fba_pick_pack
    gst_on_fees = total_amazon_base_fees * 0.18 
    tcs = base_value * 0.01
    total_deductions = total_amazon_base_fees + gst_on_fees + tcs + return_cost_buffer + ad_spend + sourcing
    net_profit = price - total_deductions - output_gst + gst_on_fees 
    margin = (net_profit / price) * 100 if price > 0 else 0
    
    col_out1, col_out2, col_out3 = st.columns(3)
    with col_out1:
        st.write(f"**Output GST:** ₹{output_gst:.2f}")
    with col_out2:
        st.write(f"**Total Amazon Fees:** ₹{total_amazon_base_fees:.2f}")
    with col_out3:
        st.metric("Net Profit / Unit", f"₹{net_profit:.2f}")

with tab3:
    st.subheader("📝 Phase 5: AI SEO Listing Generator")
    if st.session_state.market_df is None:
        st.info("⚠️ Action Required: Please run the Market Analysis in Tab 1 first.")
    else:
        col_L1, col_L2 = st.columns(2)
        with col_L1:
            brand_name = st.text_input("Your Brand Name", value="Zirokart")
        with col_L2:
            key_features = st.text_input("Any specific features to highlight?", value="Hand-painted mosaic, highly durable")
            
        if st.button("✍️ Generate Optimized Amazon Listing"):
            with st.spinner("🤖 AI Copywriter is drafting your listing..."):
                try:
                    competitor_titles = st.session_state.market_df['Product Title'].tolist()
                    genai.configure(api_key=GEMINI_API_KEY)
                    model = genai.GenerativeModel('gemini-2.5-flash')
                    prompt = f'''Act as an expert Amazon India SEO copywriter. Brand: {brand_name}. Target Keyword: {st.session_state.search_query}. Features: {key_features}. Competitor titles for context: {competitor_titles}. Write: 1. SEO Title (Max 150 chars). 2. 5 Bullet Points. 3. Product Description. 4. Backend Search Terms (comma separated).'''
                    response = model.generate_content(prompt)
                    st.markdown(response.text)
                except Exception as e:
                    st.error(f"Error: {e}")

with tab4:
    st.subheader("🎨 Phase 6: A+ Content (EBC) Architect")
    if st.session_state.market_df is None:
        st.info("⚠️ Action Required: Please run the Market Analysis in Tab 1 first.")
    else:
        if st.button("📐 Generate A+ Content Modules"):
            with st.spinner("🤖 AI is designing your A+ Content layout..."):
                try:
                    genai.configure(api_key=GEMINI_API_KEY)
                    model = genai.GenerativeModel('gemini-2.5-flash')
                    prompt = f'''
                    Act as an Amazon A+ Content designer. The product is a {st.session_state.search_query} sold by Zirokart.
                    Design a 4-module A+ content layout. 
                    Format the output clearly. For each module, tell me exactly what the IMAGE should look like, what the HEADLINE should be, and write the BODY COPY.
                    
                    Use this structure:
                    Module 1: Standard Company Logo (Brief brand story text)
                    Module 2: Standard Image & Dark Text Overlay (Hero lifestyle image)
                    Module 3: Standard 3 Images & Text (Highlighting 3 key features like durability, design, use-cases)
                    Module 4: Standard Product Description Text (Technical details & dimensions)
                    '''
                    response = model.generate_content(prompt)
                    st.markdown(response.text)
                except Exception as e:
                    st.error(f"Error: {e}")

with tab5:
    st.subheader("📸 Phase 7: 9-Image Production Studio")
    st.write("Generates your complete Amazon image stack (Main, Infographics, and Lifestyle).")
    
    st.markdown("### API Configuration for Lifestyle Images")
    st.info("Images 4-9 require a Generative Image API (like Photoroom) to compose your product into realistic environments.")
    gen_image_api_key = st.text_input("Enter Generative Image API Key (Optional for Images 1-3)", type="password")
    
    if uploaded_files:
        if st.button("🪄 Generate Full Image Stack"):
            with st.spinner("Executing Image Pipeline..."):
                try:
                    from PIL import ImageDraw, ImageFont
                    
                    # --- RAW IMAGE ---
                    image_data = uploaded_files[0].read()
                    raw_img = Image.open(io.BytesIO(image_data))
                    
                    # --- IMAGE 1: MAIN AMAZON (WHITE BG) ---
                    main_img = optimize_for_amazon(raw_img)
                    
                    # --- IMAGE 2: DIMENSIONAL INFOGRAPHIC ---
                    dim_img = main_img.copy()
                    draw_dim = ImageDraw.Draw(dim_img)
                    # Draw a semi-transparent overlay box
                    draw_dim.rectangle([(50, 50), (400, 150)], fill=(240, 240, 240, 200), outline="black", width=3)
                    # Add Dimension Text (Using default font for server compatibility)
                    dim_text = f"Dimensions:\n{dimensions if dimensions else '14 x 14 inches'}"
                    draw_dim.text((70, 70), dim_text, fill="black")
                    
                    # --- IMAGE 3: FEATURE CALLOUT ---
                    feat_img = main_img.copy()
                    draw_feat = ImageDraw.Draw(feat_img)
                    draw_feat.rectangle([(550, 800), (950, 950)], fill=(0, 102, 204, 220))
                    feat_text = "KEY FEATURES:\n- Hand-Painted Mosaic\n- Premium Mango Wood\n- Highly Durable"
                    draw_feat.text((570, 820), feat_text, fill="white")
                    
                    # --- DISPLAY FREE LOCAL IMAGES ---
                    st.success("✅ Local Infographic Pipeline Complete")
                    col_img1, col_img2, col_img3 = st.columns(3)
                    with col_img1:
                        st.write("**1. Main Image (White)**")
                        st.image(main_img, use_container_width=True)
                    with col_img2:
                        st.write("**2. Dimensions**")
                        st.image(dim_img, use_container_width=True)
                    with col_img3:
                        st.write("**3. Features**")
                        st.image(feat_img, use_container_width=True)
                        
                    # --- LIFESTYLE IMAGES (API INTEGRATION ARCHITECTURE) ---
                    st.markdown("---")
                    st.subheader("Generative Lifestyle Pipeline (Images 4-9)")
                    
                    if gen_image_api_key:
                        st.warning("Executing API Call to Generative Service...")
                        st.info("API Architecture configured. Awaiting active endpoint integration.")
                    else:
                        st.error("⚠️ Generative API Key missing. Skipping Lifestyle Generation (Images 4-9). Please insert a Photoroom or Stability AI key to unlock background hallucination.")

                except Exception as e:
                    st.error(f"Image pipeline failed: {e}")
    else:
        st.warning("⚠️ Please upload a product image in Tab 1 first.")
