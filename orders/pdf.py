from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate
from reportlab.platypus import Table
from reportlab.platypus import TableStyle
from reportlab.platypus import Paragraph
from reportlab.platypus import Spacer

from reportlab.lib.styles import getSampleStyleSheet

from reportlab.lib import colors


def build_invoice(order, response):

    doc = SimpleDocTemplate(response)

    styles = getSampleStyleSheet()

    elements = []

    elements.append(
        Paragraph(
            "<b><font size=20>DHARA</font></b>",
            styles["Title"],
        )
    )
    
    elements.append(
        Paragraph(
            "Natural Cleaning Products",
            styles["Normal"],
        )
    )
    
    elements.append(Spacer(1, 20))
    
    elements.append(

        Paragraph(

            f"<b>Invoice #{order.id}</b>",
    
            styles["Heading2"],

        )

    )

    elements.append(
    
        Paragraph(
    
            f"Customer : {order.full_name}",
    
            styles["Normal"],
    
        )
    
    )
    
    elements.append(
    
        Paragraph(
    
            f"Phone : {order.phone}",
    
            styles["Normal"],
    
        )
    
    )
    
    elements.append(
    
        Paragraph(
    
            f"Address : {order.address}",
    
            styles["Normal"],
    
        )
    
    )
    
    elements.append(
    
        Spacer(1,20)
    
    )
    
    data = [

        ["Product", "Qty", "Price", "Subtotal"]

    ]

    for item in order.items.all():
    
        data.append(
    
            [
    
                item.product.name,
    
                str(item.quantity),
    
                f"₹{item.price}",
    
                f"₹{item.subtotal}",
    
            ]
    
        )
        
    table = Table(

        data,
    
        colWidths=[3 * inch, 0.7 * inch, 1 * inch, 1.2 * inch],

    )
    
    table.setStyle(

        TableStyle(

            [

                ("BACKGROUND", (0, 0), (-1, 0), colors.darkgreen),
    
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    
                ("GRID", (0, 0), (-1, -1), 1, colors.grey),
    
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    
                ("ALIGN", (1, 1), (-1, -1), "CENTER"),
    
                ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
    
                ("BACKGROUND", (0, 1), (-1, -1), colors.beige),

            ]

        )

    )
    
    elements.append(table)

    elements.append(
    
        Spacer(1, 20)
    
    )
    
    
    elements.append(

        Paragraph(
    
            f"<b>Total : ₹{order.total_amount}</b>",
    
            styles["Heading2"],
    
        )

    )

    elements.append(
    
        Paragraph(
    
            f"Payment Status : {order.payment_status}",
    
            styles["Normal"],
    
        )
    
    )
    
    elements.append(
    
        Paragraph(
    
            f"Order Status : {order.status}",
    
            styles["Normal"],
    
        )
    
    )
    
    elements.append(
    
        Spacer(1, 20)
    
    )
    
    elements.append(

        Paragraph(
    
            "<b>Thank you for shopping with DHARA!</b>",
    
            styles["Heading2"],
    
        )

    )

    elements.append(
    
        Paragraph(
    
            "Natural Cleaning Products",
    
            styles["Normal"],
    
        )
    
    )
    
    doc.build(elements)