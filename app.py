import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.express as px
from io import BytesIO
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

# -------------------------------------------------
# PAGE CONFIGURATION
# -------------------------------------------------

st.set_page_config(
    page_title="AI Data Pipeline Builder",
    page_icon="🤖",
    layout="wide"
)

# -------------------------------------------------
# TITLE
# -------------------------------------------------

st.title("🤖 AI Data Pipeline Builder")

st.markdown("""
Welcome to the **AI Data Pipeline Builder**.

Upload a dataset and explore, clean, analyze and visualize it.
""")

# -------------------------------------------------
# SIDEBAR
# -------------------------------------------------

st.sidebar.header("Navigation")

st.sidebar.success("Step 1: Upload your dataset")

# -------------------------------------------------
# FILE UPLOADER
# -------------------------------------------------

uploaded_file = st.file_uploader(
    "Upload CSV, Excel or JSON",
    type=["csv", "xlsx", "json"]
)

# -------------------------------------------------
# LOAD DATA
# -------------------------------------------------

if uploaded_file is not None:

    try:

        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)

        elif uploaded_file.name.endswith(".xlsx"):
            df = pd.read_excel(uploaded_file)

        elif uploaded_file.name.endswith(".json"):
            df = pd.read_json(uploaded_file)

        st.success("✅ Dataset loaded successfully!")

    except Exception as e:

        st.error(f"Unable to load file: {e}")
        st.stop()

    # -------------------------------------------------
    # DATASET PREVIEW
    # -------------------------------------------------

    st.header("📄 Dataset Preview")

    st.dataframe(df, use_container_width=True)

    # -------------------------------------------------
    # BASIC INFORMATION
    # -------------------------------------------------

    st.header("📊 Dataset Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Rows", df.shape[0])

    with col2:
        st.metric("Columns", df.shape[1])

    with col3:
        st.metric(
            "Duplicate Rows",
            df.duplicated().sum()
        )

    # -------------------------------------------------
    # COLUMN NAMES
    # -------------------------------------------------

    st.header("📋 Columns")

    st.write(list(df.columns))

    # -------------------------------------------------
    # DATA TYPES
    # -------------------------------------------------

    st.header("📑 Data Types")

    datatype_df = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str)
    })

    st.dataframe(datatype_df, use_container_width=True)

    # -------------------------------------------------
    # MISSING VALUES
    # -------------------------------------------------

    st.header("❌ Missing Values")

    missing_df = pd.DataFrame({
        "Column": df.columns,
        "Missing Values": df.isnull().sum().values
    })

    st.dataframe(
        missing_df,
        use_container_width=True
    )

    # -------------------------------------------------
    # START CLEANING
    # -------------------------------------------------

    st.header("🧹 Data Cleaning")

    clean_button = st.button(
        "Clean Dataset"
    )

    if clean_button:
                # -------------------------------------------------
        # CREATE COPY OF DATASET
        # -------------------------------------------------

        cleaned_df = df.copy()

        original_rows = len(cleaned_df)

        # -------------------------------------------------
        # REMOVE DUPLICATE ROWS
        # -------------------------------------------------

        cleaned_df = cleaned_df.drop_duplicates()

        # -------------------------------------------------
        # REMOVE EMPTY ROWS
        # -------------------------------------------------

        cleaned_df = cleaned_df.dropna(how="all")

        # -------------------------------------------------
        # HANDLE MISSING VALUES
        # -------------------------------------------------

        for column in cleaned_df.columns:

            if pd.api.types.is_numeric_dtype(
                cleaned_df[column]
            ):

                cleaned_df[column] = cleaned_df[column].fillna(
                    cleaned_df[column].mean()
                )

            else:

                mode = cleaned_df[column].mode()

                if not mode.empty:

                    cleaned_df[column] = cleaned_df[column].fillna(
                        mode.iloc[0]
                    )

                else:

                    cleaned_df[column] = cleaned_df[column].fillna(
                        "Unknown"
                    )

        # -------------------------------------------------
        # SUCCESS MESSAGE
        # -------------------------------------------------

        st.success("✅ Dataset cleaned successfully!")

        # -------------------------------------------------
        # CLEANED DATASET
        # -------------------------------------------------

        st.header("📄 Cleaned Dataset")

        st.dataframe(
            cleaned_df,
            use_container_width=True
        )

        # -------------------------------------------------
        # CLEANING SUMMARY
        # -------------------------------------------------

        st.header("📋 Cleaning Summary")

        rows_after = len(cleaned_df)

        rows_removed = original_rows - rows_after

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Original Rows",
                original_rows
            )

        with col2:

            st.metric(
                "Rows After Cleaning",
                rows_after
            )

        with col3:

            st.metric(
                "Rows Removed",
                rows_removed
            )

        # -------------------------------------------------
        # DATA QUALITY REPORT
        # -------------------------------------------------

        st.header("📊 Data Quality Report")

        missing = cleaned_df.isnull().sum().sum()

        duplicates = cleaned_df.duplicated().sum()

        memory = (
            cleaned_df.memory_usage(
                deep=True
            ).sum()
            / 1024
        )

        score = 100

        if missing > 0:
            score -= 20

        if duplicates > 0:
            score -= 20

        c1, c2, c3 = st.columns(3)

        with c1:

            st.metric(
                "Quality Score",
                f"{score}%"
            )

        with c2:

            st.metric(
                "Missing Values",
                missing
            )

        with c3:

            st.metric(
                "Duplicate Rows",
                duplicates
            )

        st.info(
            f"Memory Usage: {memory:.2f} KB"
        )

        # -------------------------------------------------
        # DATA TYPES AFTER CLEANING
        # -------------------------------------------------

        st.header("📑 Data Types")

        datatype_df = pd.DataFrame({

            "Column": cleaned_df.columns,

            "Data Type": cleaned_df.dtypes.astype(str)

        })

        st.dataframe(
            datatype_df,
            use_container_width=True
        )
    
        # Drop duplicate rows
        df.drop_duplicates(inplace=True)

        # Fill missing values with mean for numeric columns
        numeric_cols = df.select_dtypes(include=np.number).columns
        df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].mean())

        # Fill missing values with mode for categorical columns
        categorical_cols = df.select_dtypes(include='object').columns
        for col in categorical_cols:
            df[col].fillna(df[col].mode()[0], inplace=True)

        st.success("✅ Dataset cleaned successfully!")

        # Show cleaned dataset preview
        st.header("📄 Cleaned Dataset Preview")
        st.dataframe(df, use_container_width=True)
                    # =====================================================
        # SEARCH RECORDS
        # =====================================================

        st.header("🔍 Search Records")

        search_text = st.text_input(
            "Search any value in the dataset"
        )

        if search_text.strip():

            search_df = cleaned_df[
                cleaned_df.astype(str).apply(
                    lambda row: row.str.contains(
                        search_text,
                        case=False,
                        na=False
                    ).any(),
                    axis=1
                )
            ]

            st.success(
                f"Found {len(search_df)} matching record(s)"
            )

            st.dataframe(
                search_df,
                use_container_width=True
            )

        # =====================================================
        # SORT DATASET
        # =====================================================

        st.header("🔃 Sort Dataset")

        sort_column = st.selectbox(
            "Select column to sort",
            cleaned_df.columns,
            key="sort_column"
        )

        sort_order = st.radio(
            "Sort Order",
            ["Ascending", "Descending"],
            horizontal=True,
            key="sort_order"
        )

        ascending = sort_order == "Ascending"

        sorted_df = cleaned_df.sort_values(
            by=sort_column,
            ascending=ascending
        )

        st.dataframe(
            sorted_df,
            use_container_width=True
        )

        # =====================================================
        # FILTER DATASET
        # =====================================================

        st.header("🎯 Filter Dataset")

        filter_column = st.selectbox(
            "Select column",
            cleaned_df.columns,
            key="filter_column"
        )

        filter_values = sorted(
            cleaned_df[filter_column]
            .dropna()
            .astype(str)
            .unique()
        )

        selected_value = st.selectbox(
            "Select value",
            filter_values,
            key="filter_value"
        )

        filtered_df = cleaned_df[
            cleaned_df[filter_column]
            .astype(str)
            == selected_value
        ]

        st.success(
            f"{len(filtered_df)} record(s) found"
        )

        st.dataframe(
            filtered_df,
            use_container_width=True
        )

        # =====================================================
        # TOP 5 RECORDS
        # =====================================================

        st.header("⬆️ Top 5 Records")

        st.dataframe(
            cleaned_df.head(),
            use_container_width=True
        )

        # =====================================================
        # BOTTOM 5 RECORDS
        # =====================================================

        st.header("⬇️ Bottom 5 Records")

        st.dataframe(
            cleaned_df.tail(),
            use_container_width=True
        )

        # =====================================================
        # RANDOM SAMPLE
        # =====================================================

        st.header("🎲 Random Sample")

        sample_size = min(5, len(cleaned_df))

        st.dataframe(
            cleaned_df.sample(
                n=sample_size,
                random_state=42
            ),
            use_container_width=True
        )

        # =====================================================
        # DATASET STATISTICS
        # =====================================================

        st.header("📊 Dataset Statistics")

        st.dataframe(
            cleaned_df.describe(
                include="all"
            ),
            use_container_width=True
        )

        # =====================================================
        # COLUMN INFORMATION
        # =====================================================

        st.header("📑 Column Summary")

        summary_df = pd.DataFrame({

            "Column": cleaned_df.columns,

            "Data Type": cleaned_df.dtypes.astype(str),

            "Missing Values": cleaned_df.isnull().sum(),

            "Unique Values": cleaned_df.nunique()

        })

        st.dataframe(
            summary_df,
            use_container_width=True
        )
                    # =====================================================
        # DATA VISUALIZATION
        # =====================================================

        st.header("📈 Data Visualization")

        numeric_columns = cleaned_df.select_dtypes(
            include=["number"]
        ).columns.tolist()

        if len(numeric_columns) > 0:

            selected_column = st.selectbox(
                "Select Numeric Column",
                numeric_columns,
                key="chart_column"
            )

            # ---------------------------------------------
            # HISTOGRAM
            # ---------------------------------------------

            st.subheader("📊 Histogram")

            fig1, ax1 = plt.subplots(figsize=(8, 4))

            ax1.hist(
                cleaned_df[selected_column].dropna(),
                bins=15,
                edgecolor="black"
            )

            ax1.set_title(
                f"Histogram of {selected_column}"
            )

            ax1.set_xlabel(selected_column)
            ax1.set_ylabel("Frequency")

            st.pyplot(fig1)

            # ---------------------------------------------
            # BOX PLOT
            # ---------------------------------------------

            st.subheader("📦 Box Plot")

            fig2, ax2 = plt.subplots(figsize=(6, 4))

            ax2.boxplot(
                cleaned_df[selected_column].dropna()
            )

            ax2.set_title(
                f"Box Plot of {selected_column}"
            )

            st.pyplot(fig2)

            # ---------------------------------------------
            # LINE CHART
            # ---------------------------------------------

            st.subheader("📈 Line Chart")

            fig3, ax3 = plt.subplots(figsize=(8, 4))

            ax3.plot(
                cleaned_df[selected_column].reset_index(drop=True),
                marker="o"
            )

            ax3.set_title(
                f"Line Chart of {selected_column}"
            )

            ax3.set_xlabel("Row")
            ax3.set_ylabel(selected_column)

            st.pyplot(fig3)

            # ---------------------------------------------
            # BAR CHART
            # ---------------------------------------------

            st.subheader("📊 Bar Chart")

            chart_df = cleaned_df.head(20)

            fig4, ax4 = plt.subplots(figsize=(10, 4))

            ax4.bar(
                chart_df.index.astype(str),
                chart_df[selected_column]
            )

            ax4.set_title(
                f"Bar Chart of {selected_column}"
            )

            ax4.set_xlabel("Row")
            ax4.set_ylabel(selected_column)

            plt.xticks(rotation=90)

            st.pyplot(fig4)

        else:

            st.warning("No numeric columns found.")

        # =====================================================
        # PIE CHART
        # =====================================================

        categorical_columns = cleaned_df.select_dtypes(
            include=["object", "string"]
        ).columns.tolist()

        if len(categorical_columns) > 0:

            st.subheader("🥧 Pie Chart")

            pie_column = st.selectbox(
                "Select Categorical Column",
                categorical_columns,
                key="pie_column"
            )

            pie_data = (
                cleaned_df[pie_column]
                .value_counts()
                .head(10)
            )

            fig5, ax5 = plt.subplots(figsize=(6, 6))

            ax5.pie(
                pie_data,
                labels=pie_data.index,
                autopct="%1.1f%%",
                startangle=90
            )

            ax5.set_title(
                f"Pie Chart of {pie_column}"
            )

            st.pyplot(fig5)

        # =====================================================
        # SCATTER PLOT
        # =====================================================

        if len(numeric_columns) >= 2:

            st.subheader("📉 Scatter Plot")

            x_column = st.selectbox(
                "X-Axis",
                numeric_columns,
                key="scatter_x"
            )

            y_column = st.selectbox(
                "Y-Axis",
                numeric_columns,
                index=1,
                key="scatter_y"
            )

            fig6, ax6 = plt.subplots(figsize=(7, 5))

            ax6.scatter(
                cleaned_df[x_column],
                cleaned_df[y_column]
            )

            ax6.set_xlabel(x_column)
            ax6.set_ylabel(y_column)
            ax6.set_title("Scatter Plot")

            st.pyplot(fig6)

        # =====================================================
        # CORRELATION MATRIX
        # =====================================================

        if len(numeric_columns) >= 2:

            st.subheader("🔥 Correlation Matrix")

            correlation = cleaned_df[
                numeric_columns
            ].corr()

            st.dataframe(
                correlation.round(2),
                use_container_width=True
            )

        # =====================================================
        # OUTLIER DETECTION
        # =====================================================

        if len(numeric_columns) > 0:

            st.header("🚨 Outlier Detection")

            outlier_column = st.selectbox(
                "Select Column",
                numeric_columns,
                key="outlier_column"
            )

            q1 = cleaned_df[outlier_column].quantile(0.25)
            q3 = cleaned_df[outlier_column].quantile(0.75)

            iqr = q3 - q1

            lower_limit = q1 - 1.5 * iqr
            upper_limit = q3 + 1.5 * iqr

            outliers = cleaned_df[
                (cleaned_df[outlier_column] < lower_limit)
                |
                (cleaned_df[outlier_column] > upper_limit)
            ]

            st.write(
                f"Lower Limit: {lower_limit:.2f}"
            )

            st.write(
                f"Upper Limit: {upper_limit:.2f}"
            )

            st.write(
                f"Outliers Found: {len(outliers)}"
            )

            st.dataframe(
                outliers,
                use_container_width=True
            )
                        # =====================================================
        # DOWNLOAD CLEANED DATASET
        # =====================================================

        st.header("📥 Download Cleaned Dataset")

        csv_data = cleaned_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="⬇ Download CSV",
            data=csv_data,
            file_name="cleaned_dataset.csv",
            mime="text/csv"
        )

        # =====================================================
        # DOWNLOAD EXCEL
        # =====================================================

        excel_buffer = BytesIO()

        with pd.ExcelWriter(
            excel_buffer,
            engine="openpyxl"
        ) as writer:

            cleaned_df.to_excel(
                writer,
                index=False,
                sheet_name="Cleaned Data"
            )

        st.download_button(
            label="⬇ Download Excel",
            data=excel_buffer.getvalue(),
            file_name="cleaned_dataset.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        # =====================================================
        # PDF REPORT
        # =====================================================

        st.header("📄 Dataset PDF Report")

        pdf_buffer = BytesIO()

        doc = SimpleDocTemplate(pdf_buffer)

        styles = getSampleStyleSheet()

        report = []

        report.append(
            Paragraph(
                "AI Data Pipeline Builder Report",
                styles["Heading1"]
            )
        )

        report.append(
            Paragraph(
                f"Rows : {len(cleaned_df)}",
                styles["BodyText"]
            )
        )

        report.append(
            Paragraph(
                f"Columns : {len(cleaned_df.columns)}",
                styles["BodyText"]
            )
        )

        report.append(
            Paragraph(
                f"Missing Values : {cleaned_df.isnull().sum().sum()}",
                styles["BodyText"]
            )
        )

        report.append(
            Paragraph(
                f"Duplicate Rows : {cleaned_df.duplicated().sum()}",
                styles["BodyText"]
            )
        )

        doc.build(report)

        st.download_button(
            label="⬇ Download PDF Report",
            data=pdf_buffer.getvalue(),
            file_name="dataset_report.pdf",
            mime="application/pdf"
        )

        # =====================================================
        # COLUMN STATISTICS
        # =====================================================

        st.header("📊 Column Statistics")

        numeric_columns = cleaned_df.select_dtypes(
            include=["number"]
        ).columns

        if len(numeric_columns) > 0:

            statistics = pd.DataFrame({

                "Mean":
                cleaned_df[numeric_columns].mean(),

                "Median":
                cleaned_df[numeric_columns].median(),

                "Minimum":
                cleaned_df[numeric_columns].min(),

                "Maximum":
                cleaned_df[numeric_columns].max(),

                "Standard Deviation":
                cleaned_df[numeric_columns].std()

            })

            st.dataframe(
                statistics,
                use_container_width=True
            )

        # =====================================================
        # AI DATASET INSIGHTS
        # =====================================================

        st.header("🤖 AI Dataset Insights")

        st.success(
            "Automatic dataset insights generated."
        )

        st.write(
            f"• Total Rows : {len(cleaned_df)}"
        )

        st.write(
            f"• Total Columns : {len(cleaned_df.columns)}"
        )

        st.write(
            f"• Missing Values : {cleaned_df.isnull().sum().sum()}"
        )

        st.write(
            f"• Duplicate Rows : {cleaned_df.duplicated().sum()}"
        )

        if len(numeric_columns) > 0:

            highest_average = (
                cleaned_df[numeric_columns]
                .mean()
                .idxmax()
            )

            st.write(
                f"• Column with highest average value : {highest_average}"
            )

        # =====================================================
        # DATASET HEALTH CHECK
        # =====================================================

        st.header("🩺 Dataset Health Check")

        health = "Excellent"

        if cleaned_df.isnull().sum().sum() > 0:
            health = "Good"

        if cleaned_df.duplicated().sum() > 0:
            health = "Needs Improvement"

        st.metric(
            "Dataset Health",
            health
        )
                    # =====================================================
        # KPI DASHBOARD
        # =====================================================

        st.header("📊 KPI Dashboard")

        total_rows = len(cleaned_df)
        total_columns = len(cleaned_df.columns)
        missing_values = cleaned_df.isnull().sum().sum()
        duplicate_rows = cleaned_df.duplicated().sum()

        kpi1, kpi2, kpi3, kpi4 = st.columns(4)

        kpi1.metric(
            "Rows",
            total_rows
        )

        kpi2.metric(
            "Columns",
            total_columns
        )

        kpi3.metric(
            "Missing Values",
            missing_values
        )

        kpi4.metric(
            "Duplicate Rows",
            duplicate_rows
        )

        # =====================================================
        # NUMERIC COLUMN SUMMARY
        # =====================================================

        st.header("📈 Numeric Column Summary")

        numeric_columns = cleaned_df.select_dtypes(
            include=["number"]
        ).columns.tolist()

        if numeric_columns:

            selected_numeric = st.selectbox(
                "Select Numeric Column",
                numeric_columns,
                key="numeric_summary"
            )

            summary = pd.DataFrame({

                "Statistic": [
                    "Mean",
                    "Median",
                    "Minimum",
                    "Maximum",
                    "Standard Deviation"
                ],

                "Value": [

                    cleaned_df[selected_numeric].mean(),

                    cleaned_df[selected_numeric].median(),

                    cleaned_df[selected_numeric].min(),

                    cleaned_df[selected_numeric].max(),

                    cleaned_df[selected_numeric].std()

                ]

            })

            st.dataframe(
                summary,
                use_container_width=True
            )

        # =====================================================
        # CORRELATION MATRIX
        # =====================================================

        if len(numeric_columns) >= 2:

            st.header("🔥 Correlation Matrix")

            correlation = cleaned_df[
                numeric_columns
            ].corr()

            st.dataframe(
                correlation.round(2),
                use_container_width=True
            )

        # =====================================================
        # MISSING VALUE SUMMARY
        # =====================================================

        st.header("❌ Missing Value Summary")

        missing_table = pd.DataFrame({

            "Column": cleaned_df.columns,

            "Missing Values": cleaned_df.isnull().sum().values,

            "Percentage":

            (
                cleaned_df.isnull().sum()
                / len(cleaned_df)
                * 100
            ).round(2)

        })

        st.dataframe(
            missing_table,
            use_container_width=True
        )

        # =====================================================
        # DUPLICATE RECORD VIEWER
        # =====================================================

        st.header("📋 Duplicate Records")

        duplicate_df = cleaned_df[
            cleaned_df.duplicated()
        ]

        if len(duplicate_df) == 0:

            st.success(
                "No duplicate records found."
            )

        else:

            st.warning(
                f"{len(duplicate_df)} duplicate rows found."
            )

            st.dataframe(
                duplicate_df,
                use_container_width=True
            )

        # =====================================================
        # COLUMN PROFILER
        # =====================================================

        st.header("📝 Column Profiler")

        selected_column = st.selectbox(

            "Select Column",

            cleaned_df.columns,

            key="column_profile"

        )

        st.write(
            "**Data Type:**",
            cleaned_df[selected_column].dtype
        )

        st.write(
            "**Unique Values:**",
            cleaned_df[selected_column].nunique()
        )

        st.write(
            "**Missing Values:**",
            cleaned_df[selected_column].isnull().sum()
        )

        st.write(
            "**Most Frequent Value:**"
        )

        mode = cleaned_df[selected_column].mode()

        if not mode.empty:

            st.success(mode.iloc[0])

        else:

            st.info("No mode available.")

        # =====================================================
        # DATASET COMPLETENESS
        # =====================================================

        st.header("✅ Dataset Completeness")

        completeness = (

            (
                cleaned_df.notnull().sum().sum()

                /

                (
                    cleaned_df.shape[0]
                    * cleaned_df.shape[1]
                )

            )

            * 100

        )

        st.metric(
            "Completeness",
            f"{completeness:.2f}%"
        )
                    # =====================================================
        # INTERACTIVE PLOTLY CHARTS
        # =====================================================

        st.header("📈 Interactive Plotly Charts")

        numeric_columns = cleaned_df.select_dtypes(
            include=["number"]
        ).columns.tolist()

        if len(numeric_columns) > 0:

            chart_column = st.selectbox(
                "Select Numeric Column",
                numeric_columns,
                key="plotly_column"
            )

            fig = px.histogram(
                cleaned_df,
                x=chart_column,
                title=f"Distribution of {chart_column}"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        # =====================================================
        # INTERACTIVE SCATTER PLOT
        # =====================================================

        if len(numeric_columns) >= 2:

            st.subheader("📉 Interactive Scatter Plot")

            x_axis = st.selectbox(
                "X Axis",
                numeric_columns,
                key="plotly_x"
            )

            y_axis = st.selectbox(
                "Y Axis",
                numeric_columns,
                index=1,
                key="plotly_y"
            )

            scatter = px.scatter(
                cleaned_df,
                x=x_axis,
                y=y_axis,
                title=f"{x_axis} vs {y_axis}"
            )

            st.plotly_chart(
                scatter,
                use_container_width=True
            )

        # =====================================================
        # COLUMN VALUE COUNTS
        # =====================================================

        st.header("📋 Value Counts")

        category_columns = cleaned_df.select_dtypes(
            include=["object", "string"]
        ).columns.tolist()

        if len(category_columns) > 0:

            selected_category = st.selectbox(
                "Select Categorical Column",
                category_columns,
                key="value_counts"
            )

            st.dataframe(
                cleaned_df[selected_category]
                .value_counts()
                .reset_index()
                .rename(
                    columns={
                        "index": "Value",
                        selected_category: "Count"
                    }
                ),
                use_container_width=True
            )

        # =====================================================
        # AI DATA SUMMARY
        # =====================================================

        st.header("🤖 AI Data Summary")

        st.info("Automatic observations generated from your dataset.")

        st.write(f"✅ Total Rows: {len(cleaned_df)}")

        st.write(f"✅ Total Columns: {len(cleaned_df.columns)}")

        st.write(
            f"✅ Missing Values: {cleaned_df.isnull().sum().sum()}"
        )

        st.write(
            f"✅ Duplicate Rows: {cleaned_df.duplicated().sum()}"
        )

        if len(numeric_columns) > 0:

            highest_mean = (
                cleaned_df[numeric_columns]
                .mean()
                .idxmax()
            )

            lowest_mean = (
                cleaned_df[numeric_columns]
                .mean()
                .idxmin()
            )

            st.write(
                f"📈 Highest Average Column: **{highest_mean}**"
            )

            st.write(
                f"📉 Lowest Average Column: **{lowest_mean}**"
            )

        # =====================================================
        # DATASET INFORMATION
        # =====================================================

        st.header("📑 Dataset Information")

        info_df = pd.DataFrame({

            "Column": cleaned_df.columns,

            "Data Type":
            cleaned_df.dtypes.astype(str),

            "Unique Values":
            cleaned_df.nunique(),

            "Missing Values":
            cleaned_df.isnull().sum()

        })

        st.dataframe(
            info_df,
            use_container_width=True
        )

        # =====================================================
        # MEMORY USAGE
        # =====================================================

        st.header("💾 Memory Usage")

        memory = (
            cleaned_df.memory_usage(
                deep=True
            ).sum()
            / 1024
        )

        st.metric(
            "Memory Used (KB)",
            f"{memory:.2f}"
        )

        # =====================================================
        # FINAL PROJECT STATUS
        # =====================================================

        st.success(
            "✅ Project is almost complete."
        )

        st.info(
            "Only Part 8 remains."
        )
                    # =====================================================
        # FINAL DASHBOARD SUMMARY
        # =====================================================

        st.header("🎯 Final Dashboard Summary")

        total_rows = len(cleaned_df)
        total_columns = len(cleaned_df.columns)
        missing_values = cleaned_df.isnull().sum().sum()
        duplicate_rows = cleaned_df.duplicated().sum()

        quality_score = 100

        if missing_values > 0:
            quality_score -= 20

        if duplicate_rows > 0:
            quality_score -= 20

        if quality_score < 0:
            quality_score = 0

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Rows", total_rows)
        c2.metric("Columns", total_columns)
        c3.metric("Quality Score", f"{quality_score}%")
        c4.metric("Memory (KB)", f"{cleaned_df.memory_usage(deep=True).sum()/1024:.2f}")

        # =====================================================
        # FINAL DATA PREVIEW
        # =====================================================

        st.header("📄 Final Dataset Preview")

total_rows = len(cleaned_df)

if total_rows > 1:
    preview_rows = st.slider(
        "Rows to Preview",
        min_value=1,
        max_value=min(100, total_rows),
        value=min(10, total_rows)
    )
else:
    preview_rows = total_rows

st.dataframe(
    cleaned_df.head(preview_rows),
    use_container_width=True
)

        # =====================================================
        # PROJECT INFORMATION
        # =====================================================

st.header("ℹ️ Project Information")

st.markdown("""
### AI Data Pipeline Builder

This application can:

- 📂 Upload CSV, Excel and JSON files
- 🧹 Automatically clean datasets
- 🔍 Search records
- 🎯 Filter records
- 🔃 Sort datasets
- 📊 Analyze data quality
- 📈 Generate visualizations
- 🚨 Detect outliers
- 📥 Export cleaned datasets
- 📄 Generate PDF reports
- 🤖 Generate AI-style dataset insights
""")

        # =====================================================
        # RESET BUTTON
        # =====================================================

st.header("🔄 Reset")

if st.button("Clear Screen"):

            st.cache_data.clear()

            st.success(
                "Application cache cleared successfully."
            )

        # =====================================================
        # SIDEBAR INFORMATION
        # =====================================================

st.sidebar.markdown("---")

st.sidebar.success("✅ Project Completed")

st.sidebar.write(
            "AI Data Pipeline Builder v2.0"
        )

st.sidebar.write(
            "Developed using:"
        )

st.sidebar.write("• Streamlit")
st.sidebar.write("• Pandas")
st.sidebar.write("• NumPy")
st.sidebar.write("• Matplotlib")
st.sidebar.write("• Plotly")

        # =====================================================
        # FOOTER
        # =====================================================

st.markdown("---")

st.markdown(
            """
<div style='text-align:center;'>

## 🎉 AI Data Pipeline Builder

Professional Data Cleaning and Analysis Tool

Built with ❤️ using Streamlit

</div>
""",
            unsafe_allow_html=True
        )