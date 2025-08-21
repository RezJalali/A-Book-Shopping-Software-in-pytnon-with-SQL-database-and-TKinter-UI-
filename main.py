import database.py

from sklearn.gaussian_process.kernels import Product
from shapely.speedups import available

# Create a Database file
database = Database('SMS_DB.db')

class ShoppingManagement:
    def __init__(self,master):
        self.master = master
        self.master.title('Shopping Management System (SMS)')
        self.master['pady'] = 10
        self.widgets()

    def widgets(self):

        self.display_panel = tk.Text(self.master,width=60)
        self.display_panel.grid(row=0,column=0,columnspan=5,padx=15,pady=15)
        style = ttk.Style()
        style.configure('TButton',font=('B Nazanin',14))
        ttk.Button(text='Enter Product', command=self.add_product, style='TButton', width=15).grid(row=1, column=4,padx=10)
        ttk.Button(text='Product Search',command=self.search_product,style='TButton',width=15).grid(row=1,column=3,padx=10)
        ttk.Button(text='Product History',command=self.history_product, style='TButton', width=15).grid(row=1, column=2, padx=10)
        ttk.Button(text='Exchange Product', command=self.trade, style='TButton', width=15).grid(row=2, column=3, padx=10)
        ttk.Button(text='Close', command=self.master.destroy, style='TButton', width=15).grid(row=2, column=4,padx=10)
        # ttk.Button(text='Change Product', style='TButton', width=15).grid(row=2, column=3, padx=10)
        ttk.Button(text='Sale Report', command =self.financial_report,style='TButton', width=15).grid(row=2, column=2, padx=10)
        ttk.Button(text='Show Stock', command=self.show_all, style='TButton', width=15).grid(row=2, column=1, padx=10)
        ttk.Button(text='Add File',command=self.add_file, style='TButton', width=15).grid(row=1, column=1, padx=10)

        #Scrollbar
        scrollbar = ttk.Scrollbar(self.master)
        self.display_panel.configure(yscrollcommand=scrollbar.set)
        scrollbar.configure(command=self.display_panel.yview)
        scrollbar.grid(row=0, column=4, sticky=(tk.E,tk.N, tk.S))

        # Reading selected rows
        # self.display_panel.bind('<ButtonRelease-1>',self.get_selected_row)

    def show_all(self):
        rows = database.select_all('Products')
        self.display_panel.delete(1.0, tk.END)
        for row in rows:
            self.display_panel.insert(tk.END,f"ID: {row[0]}\nProduct Name: {row[1]}\nBuying Price: ${row[2]}\nSale Price: ${row[3]}\nCount: {row[4]}\n{'-' * 40}\n")


    # except:
    #     messagebox.showerror(message='Something went wrong!')

    def search_product(self):
        def search_product2():
            entered_name = self.search_name_entry.get()
            Q = 'SELECT * FROM Products WHERE Name LIKE ?'
            P = ('%' + entered_name + '%',)
            result = database.search(Q, P)
            self.display_panel.delete(1.0, tk.END)
            for row in result:
                self.display_panel.insert(tk.END, chars=f'ID:{row[0]}\n Product Name: {row[1]}\n Buying Price: {row[2]}\n Sale Price: {row[3]}\n Product Count:  {row[4]}\n{"-"*40}\n')
        search_window = tk.Toplevel(self.master)
        search_window.geometry('400x200')
        ttk.Label(search_window,text='Product Name').pack(pady=5)
        self.search_name_entry = ttk.Entry(search_window)
        self.search_name_entry.pack(pady=5)
        ttk.Button(search_window,text='Search',command=search_product2).pack(pady=10)
        ttk.Button(search_window, text='Close', command=search_window.destroy).pack()



    def add_file(self):
        path = filedialog.askopenfilename(filetypes=[("Text files", "*.txt"), ("CSV files", "*.csv"), ("All files", "*.*")])

        def add_row(line):
            name, buy_p, Sale_p, count = line

            def save_product(name, buy_p, Sale_p, count):
                Q = "INSERT INTO Products VALUES (NULL,?,?,?,?)"
                P = (name, buy_p, Sale_p, count,)
                try:
                    database.insert(Q, P)
                except:
                    messagebox.showerror(message='Something went wrong!')

            save_product(name, buy_p, Sale_p, count)

        if path:
            products = []
            with open(path, 'r', encoding='utf-8') as file:
                lines = file.readlines()
                for line in lines:
                    new_product = line.split(',')
                    add_row(new_product)
                    messagebox.showinfo(message=f'{new_product[0]} با موفقیت اضافه شد ')
                    # except:
                    #     messagebox.showerror(message='داده ها باید به فرمت زیر در فایل متنی آماده شوند: \n نام  قیمت خرید   قیمت فروش   تعداد')

    def history_product(self):
        def history_func():
            history_product_name = self.history_option.get()
            Q = """SELECT t.Id,t.T_date,p.Name,t.Transaction_type,t.Quantity,p.Purchase_P, p.Sale_P 
                FROM Transactions t 
                JOIN Products p ON t.Product_ID = p.ID 
                WHERE p.Name = ? 
                ORDER BY t.T_date"""
            P = (history_product_name,)
            results = database.select(Q,P)
            self.display_panel.delete(1.0, tk.END)
            for row in results:
                if row[3] == 'Buy':
                    self.display_panel.insert(tk.END,
                    chars=f'ID:{row[0]}\n Transaction Date:  {row[1]}\n Product Name: {row[2]}\n Transaction Type : {row[3]}\n Product Count:  {row[4]}\n Buying Price : {row[5]}\n {"-"*40}\n')
                elif row[3] == 'Sale':
                    self.display_panel.insert(tk.END,
                    chars=f'ID:{row[0]}\n Transaction Date:  {row[1]}\n Product Name: {row[2]}\n Transaction Type: {row[3]}\n Product Count:  {row[4]}\n Sale Price: {row[6]}\n {"-"*40}\n')
                else:
                    messagebox.showerror('Something went wrong!')
        history_window = tk.Toplevel(self.master)
        history_window.geometry('300x200')
        history_window.title('Show History of Product')
        products = [x[1] for x in database.select_all('Products')]
        ttk.Label(history_window,text='Choose Products').pack(pady=5)
        self.history_option = ttk.Combobox(history_window, values=products)
        self.history_option.pack(pady=5)
        ttk.Button(history_window,text='Show History',command=history_func).pack()
        ttk.Button(history_window, text='Close', command=history_window.destroy).pack(pady=10)




    def add_product(self):
        app_prod_window = tk.Toplevel(self.master)
        app_prod_window.title('Addin New Product')
        ttk.Label(app_prod_window, text='Product Name').grid(row=0, column=3)
        global newname_entry, newpurchase_entry, newsale_entry, newstock_entry
        self.name_entry = ttk.Entry(app_prod_window)
        self.name_entry.grid(row=0, column=2)
        ttk.Label(app_prod_window, text='Buying Price').grid(row=0, column=1)
        self.purchase_entry = ttk.Entry(app_prod_window)
        self.purchase_entry.grid(row=0, column=0)
        ttk.Label(app_prod_window, text='Sale Price').grid(row=1, column=3)
        self.sale_entry = ttk.Entry(app_prod_window)
        self.sale_entry.grid(row=1, column=2)
        ttk.Label(app_prod_window, text='Count').grid(row=1, column=1)
        self.stock_entry = ttk.Entry(app_prod_window)
        self.stock_entry.grid(row=1, column=0)
        def save_product():
            Q = "INSERT INTO Products VALUES (NULL,?,?,?,?)"
            P = self.name_entry.get(), self.purchase_entry.get(), self.sale_entry.get(), self.stock_entry.get()
            try:
                database.insert(Q, P)
                self.name_entry.delete(0, tk.END)
                self.purchase_entry.delete(0, tk.END)
                self.sale_entry.delete(0, tk.END)
                self.sale_entry.delete(0, tk.END)
                self.stock_entry.delete(0, tk.END)
                ttk.Label(app_prod_window,text='Product was added to the database successfully').grid(row=5,column=0,columnspan=4)
            except:
                messagebox.showerror(message='Something went wrong!')

        ttk.Button(app_prod_window, text='Save', command=save_product, width=30).grid(row=2, column=0,columnspan=3)
        ttk.Button(app_prod_window, text='Close', command=app_prod_window.destroy, width=30).grid(row=3, column=0,columnspan=3)

    def trade(self):
        trade_window = tk.Toplevel(self.master)
        trade_window.geometry('300x300')
        trade_window.title('Product Transaction')
        ttk.Label(trade_window,text='Choose Product').pack(pady=10)
        products = [x[1] for x in database.select_all('Products')]
        self.trade_option = ttk.Combobox(trade_window,values=products)
        self.trade_option.pack(pady=5)
        ttk.Label(trade_window,text='Count').pack()
        self.trade_quantity = ttk.Entry(trade_window)
        self.trade_quantity.pack()

        var = tk.StringVar()
        ttk.Radiobutton(trade_window,text='Buy',value='Buy',variable=var).pack()
        ttk.Radiobutton(trade_window, text='Sale', value='Sale',variable=var).pack()

        def trade_action():
            product_trade = self.trade_option.get()
            quantity_trade = int(self.trade_quantity.get())
            trans_date = datetime.now().strftime('%Y-%m-%d')
            trade_type = var.get()
            if trade_type == 'فروش':
                Q = "SELECT Id,Stock FROM Products WHERE Name = ?"
                P = (product_trade,)
                the_product = database.select(Q,P)[0]
                product_id = the_product[0]
                available_stock = int(the_product[1])
                if quantity_trade <= available_stock:
                    new_quantity = available_stock-quantity_trade
                    Q = "UPDATE Products SET Stock = ? WHERE Name = ?"
                    P = (new_quantity,product_trade,)
                    database.update_values(Q,P)
                    Q_trans = "INSERT INTO Transactions VALUES(NULL,?,?,?,?)"
                    P_trans = (trans_date,trade_type,quantity_trade,product_id)
                    database.insert(Q_trans,P_trans)
                    messagebox.showinfo(message='Transaction was done successfully!')
                else:
                    messagebox.showwarning(message='Not enough number of products in the stuck!')
            elif trade_type == 'خرید':
                Q = "SELECT Id,Stock FROM Products WHERE Name = ?"
                P = (product_trade,)
                the_product = database.select(Q,P)[0]
                product_id = the_product[0]
                available_stock = int(the_product[1])
                new_quantity = available_stock+quantity_trade
                Q = "UPDATE Products SET Stock = ? WHERE Name = ?"
                P = (new_quantity,product_trade,)
                database.update_values(Q,P)
                Q_trans = "INSERT INTO Transactions VALUES(NULL,?,?,?,?)"
                P_trans = (trans_date,trade_type,quantity_trade,product_id,)
                database.insert(Q_trans,P_trans)
                messagebox.showinfo(message='Transaction was done successfully!')

        ttk.Button(trade_window,text='Apply Transaction',command=trade_action).pack()
        ttk.Button(trade_window,text='Close',command=trade_window.destroy).pack()

    def financial_report(self):
        finance_window = tk.Toplevel(self.master)
        finance_window.geometry('280x180')
        finance_window.title('Reporting Transactions')

        ttk.Label(finance_window, text=":از").grid(row=0, column=0, padx=5,pady=10)
        start_date = DateEntry(finance_window, width=12, background='darkblue', foreground='white', borderwidth=2)
        start_date.grid(row=0, column=1, padx=5,pady=10)
        ttk.Label(finance_window,text=':تا').grid(row=0, column=2, padx=5,pady=10)
        end_date = DateEntry(finance_window,width=12,background='orange',foreground='black',borderwidth=2)
        end_date.grid(row=0, column=3, padx=5,pady=10)
        def report_action():
            date1 = start_date.get_date().strftime('%Y-%m-%d')
            date2 = end_date.get_date().strftime('%Y-%m-%d')

            def calculate_statistics(report_type, results):
                if not results:
                    return "No data available for this period.\n"

                total_count = sum(row[1] for row in results)
                total_value = sum(row[2] for row in results)
                max_value_product = max(results, key=lambda x: x[2])
                min_value_product = min(results, key=lambda x: x[2])

                report = (f"{report_type} Report \n"
                          f" Count {report_type}: {total_count}\n"
                          f"Total Price {report_type} : ${total_value:.2f}\n"
                          f"Most Expensive Transaction:\n{max_value_product[0]}  Unit Price: - {max_value_product[3]:.2f} Count: - {max_value_product[1]}\n"
                          f"Least Expensive Transaction:\n{min_value_product[0]}  Unit Price: - {min_value_product[3]:.2f} Count: -  {min_value_product[1]}\n")

                return report

            Q = {
            "Buy": """
                SELECT p.Name, t.Quantity, t.Quantity * p.Sale_P, p.Sale_P
                FROM Products p
                JOIN Transactions t ON p.Id = t.Product_id
                WHERE t.Transaction_type = 'Buy'
            """,
            "Sale": """
                SELECT p.Name, t.Quantity, t.Quantity * p.Purchase_P, p.Purchase_P
                FROM Products p
                JOIN Transactions t ON p.Id = t.Product_id
                WHERE t.Transaction_type = 'Sale'
            """}

            self.display_panel.delete(1.0, tk.END)
            self.display_panel.insert(tk.END, f"Transaction Report({date1} to {date2}):\n\n")

            for report_type, query in Q.items():
                results = database.select(query, None)
                statis = calculate_statistics(report_type,results)
                if statis:
                    self.display_panel.insert(tk.END, f"{statis}")
                else:
                    self.display_panel.insert(tk.END, "No data available for this period.\n")

                self.display_panel.insert(tk.END, '-' * 40)
        ttk.Button(finance_window,command=report_action,text='Report',width=20).grid(row=1,column=0,columnspan=4,pady=15)
        ttk.Button(finance_window,command=finance_window.destroy, text='Close', width=20).grid(row=2, column=0, columnspan=4)

if __name__=="__main__":
    root = tk.Tk()
    app = ShoppingManagement(root)
    root.mainloop()
