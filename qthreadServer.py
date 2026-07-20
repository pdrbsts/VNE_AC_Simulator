from PyQt6.QtCore import QThread, pyqtSignal
import time
import sqlite3
import http.server
import ssl
import json
from io import BytesIO
import threading
import socketserver
import sys
import traceback
import datetime

HTTP = (80, False)
HTTPS = (443, True)
LISTENERS = [HTTP, HTTPS]

class ThreadServerQT(QThread):
    __instance = None
    class __ThreadServerQT(QThread):
        myHdl = None
        signal1 = pyqtSignal(str)
        class myHandler(http.server.BaseHTTPRequestHandler):
            objectEmit = None
            filePrint = None
            def getDbData(self, property):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'SELECT VALORE FROM PROPERTIES WHERE NOME=\'' + str(property) + '\''
                c.execute(query)
                row = c.fetchone()
                conn.close()
                return row[0]
            def setDbData(self, property, value):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'UPDATE PROPERTIES SET VALORE=\'' + str(value) + '\' WHERE NOME=\'' + str(property) + '\''
                c.execute(query)
                conn.commit()
                conn.close()
            def getDbCoins(self, moneta):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'SELECT NUMERO,FONDOCASSA,MAX_LEVEL,ACCETTA,RICICLA FROM CONTENT_COINS WHERE VALORE=' + str(moneta)
                c.execute(query)
                row = c.fetchone()
                conn.close()
                return row
            def getDbRecycler(self, cassetta):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'SELECT VALORE,NUMERO FROM CONTENT_RECYCLER WHERE CASSETTA=' + str(cassetta) + ' AND USED=1'
                c.execute(query)
                row = c.fetchone()
                conn.close()
                return [row[0], row[1]]
            def getResult(self):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'SELECT RESP FROM WAIT_RESULT WHERE 1'
                c.execute(query)
                row = c.fetchone()
                conn.close()
                return str(row[0])
            def setResult(self, valore):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'UPDATE WAIT_RESULT SET RESP=\'' + valore + '\' WHERE 1'
                c.execute(query)
                conn.commit()
                conn.close()
            def getStatusPayment(self, id):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'SELECT STATO,DOVUTO,INSERITO,RESTO,OPERATORE FROM PAGAMENTO WHERE ID=\'' + id + '\''
                c.execute(query)
                row = c.fetchone()
                conn.close()
                return row
            def getPendingPayment(self):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'SELECT ID,DOVUTO FROM PAGAMENTO WHERE STATO=0'
                c.execute(query)
                rows = c.fetchall()
                conn.close()
                return rows
            def getAllPayments(self, dateStart, dateEnd):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'SELECT TIMESTAMP,ID,STATO,DOVUTO,INSERITO,RESTO,OPERATORE,ANNULLATO,REFUND FROM PAGAMENTO WHERE                 (TIMESTAMP <= ' + str(dateEnd) + ' AND TIMESTAMP > ' + str(dateStart) + ')'
                c.execute(query)
                rows = c.fetchall()
                conn.close()
                return rows
            def getRimborso(self, id):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'SELECT STATO,DOVUTO,REFUND FROM PAGAMENTO WHERE ID=\'' + str(id) + '\''
                c.execute(query)
                rows = c.fetchone()
                conn.close()
                return rows
            def getRefundStatus(self, id):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'SELECT DOVUTO,REFUND,REFUND_ON FROM PAGAMENTO WHERE ID=\'' + str(id) + '\''
                c.execute(query)
                rows = c.fetchone()
                conn.close()
                return rows
            def setLivelliMonete(self, taglio, valore):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'UPDATE CONTENT_COINS SET NUMERO=' + str(valore) + ' WHERE VALORE=' + str(taglio)
                c.execute(query)
                conn.commit()
                conn.close()
            def setLivelliBanconote(self, taglio, valore):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'UPDATE CONTENT_RECYCLER SET NUMERO=' + str(valore) + ' WHERE CASSETTA=' + str(taglio)
                c.execute(query)
                conn.commit()
                conn.close()
            def getLivelliMinimiMonete(self, valore):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'SELECT FONDOCASSA FROM CONTENT_COINS WHERE VALORE=' + str(valore)
                c.execute(query)
                row = c.fetchone()
                conn.close()
                return int(row[0])
            def setLivelliMinimiMonete(self, taglio, valore):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'UPDATE CONTENT_COINS SET FONDOCASSA=' + str(valore) + ' WHERE VALORE=' + str(taglio)
                c.execute(query)
                conn.commit()
                conn.close()
            def setLivelliMassimiMonete(self, taglio, valore):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'UPDATE CONTENT_COINS SET MAX_LEVEL=' + str(valore) + ' WHERE VALORE=' + str(taglio)
                c.execute(query)
                conn.commit()
                conn.close()
            def setAccettaMonete(self, taglio, valore):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'UPDATE CONTENT_COINS SET ACCETTA=' + str(valore) + ' WHERE VALORE=' + str(taglio)
                c.execute(query)
                conn.commit()
                conn.close()
            def setRiciclaMonete(self, taglio, valore):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'UPDATE CONTENT_COINS SET RICICLA=' + str(valore) + ' WHERE VALORE=' + str(taglio)
                c.execute(query)
                conn.commit()
                conn.close()
            def getLivelliMinimiBanconote(self, cassetta):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'SELECT FONDOCASSA FROM CONTENT_RECYCLER WHERE CASSETTA=' + str(cassetta) + ' AND USED=1'
                c.execute(query)
                row = c.fetchone()
                conn.close()
                return int(row[0])
            def setLivelliMinimiBanconote(self, cassetta, valore):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'UPDATE CONTENT_RECYCLER SET FONDOCASSA=' + str(valore) + ' WHERE CASSETTA=' + str(cassetta) + ' AND USED=1'
                c.execute(query)
                conn.commit()
                conn.close()
            def getLivelliMassimiBanconote(self, cassetta):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'SELECT MAX_LEVEL FROM CONTENT_RECYCLER WHERE CASSETTA=' + str(cassetta) + ' AND USED=1'
                c.execute(query)
                row = c.fetchone()
                conn.close()
                return int(row[0])
            def setLivelliMassimiBanconote(self, cassetta, valore):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'UPDATE CONTENT_RECYCLER SET MAX_LEVEL=' + str(valore) + ' WHERE CASSETTA=' + str(cassetta) + ' AND USED=1'
                c.execute(query)
                conn.commit()
                conn.close()
            def setCassetteDenom(self, cassette, denom):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'UPDATE CONTENT_RECYCLER SET VALORE=' + str(denom) + ' WHERE CASSETTA=' + str(cassette) + ' AND USED=1'
                c.execute(query)
                conn.commit()
                conn.close()
            def getTotalPayments(self):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'SELECT SUM(DOVUTO),SUM(INSERITO),SUM(RESTO) FROM PAGAMENTO'
                c.execute(query)
                row = c.fetchone()
                if row[0] == None:
                    return [0, 0, 0]
                conn.close()
                return row
            def resetTotalPayments(self):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'DELETE FROM PAGAMENTO WHERE 1'
                c.execute(query)
                c.execute('commit')
            def getTotalContent(self):
                totale = 0
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'SELECT SUM(VALORE*NUMERO) FROM CONTENT_COINS WHERE 1'
                c.execute(query)
                row = c.fetchone()
                totale += int(row[0])
                query = 'SELECT SUM(VALORE*NUMERO) FROM CONTENT_RECYCLER WHERE USED=1'
                c.execute(query)
                row = c.fetchone()
                totale += int(row[0])
                conn.close()
                return totale
            def getTotalIn(self):
                totale = 0
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'SELECT SUM(VALORE) FROM REFILL WHERE TIPO=\'REFILL\''
                c.execute(query)
                row = c.fetchone()
                print(row)
                if row[0] == None:
                    return 0
                totale += int(row[0])
                return totale
            def getTotalOut(self):
                totale = 0
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'SELECT SUM(VALORE) FROM REFILL WHERE TIPO=\'SVUOTA\' OR TIPO=\'PRELIEVO\''
                c.execute(query)
                row = c.fetchone()
                if row[0] == None:
                    return 0
                totale += int(row[0])
                return totale
            def resetTotalInOut(self):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'DELETE FROM REFILL WHERE 1'
                c.execute(query)
                c.execute('commit')
            def updateOpDone(self, tipo, valore):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                query = 'SELECT VALORE FROM REFILL WHERE TIPO=\'' + str(tipo) + '\''
                c.execute(query)
                row = c.fetchone()
                if row == None:
                    query = 'INSERT INTO REFILL (TIPO,VALORE) VALUES(\'' + tipo + '\',' + str(valore) + ')'
                else:
                    query = 'UPDATE REFILL SET VALORE=VALORE+' + str(valore) + ' WHERE TIPO=\'' + str(tipo) + '\''
                c.execute(query)
                conn.commit()
                conn.close()
            def getStackerDetails(self):
                # The denominations come from the table, not from a literal:
                # 192.168.1.218 reports every note the stacker knows about,
                # which includes 20000 and 50000. STACKER_CONTENT already had
                # all seven rows while the old literal listed only five.
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                dict = {}
                c.execute('SELECT DENOM,NUMERO FROM STACKER_CONTENT ORDER BY DENOM')
                for row in c.fetchall():
                    dict[int(row[0])] = int(row[1])
                conn.close()
                return dict
            def resetContentStacker(self):
                conn = sqlite3.connect('db.s3db')
                c = conn.cursor()
                c.execute('UPDATE STACKER_CONTENT SET NUMERO=0')
                conn.commit()
                conn.close()
                return 1
            def do_GET(self):
                # The command API is POST-only: a GET carries no body, so there
                # is no 'tipo' to act on. Answer with the same generic error
                # payload the rest of the API already uses for a request it
                # cannot process, rather than let BaseHTTPRequestHandler reply
                # 501 with an HTML page -- callers of this endpoint parse JSON.
                jsonDict = {}
                jsonDict['req_status'] = 2
                jsonDict['mess'] = 100
                respMacchina = json.dumps(jsonDict)
                try:
                    self.filePrint = open('log/log.txt', 'a')
                    try:
                        print(datetime.datetime.now().strftime('%d-%m-%Y %H:%M:%S.%f') + ' RECEIVED GET: ' + str(self.path), file=self.filePrint)
                        print(datetime.datetime.now().strftime('%d-%m-%Y %H:%M:%S.%f') + ' RESPONSE: ' + str(respMacchina), file=self.filePrint)
                    finally:
                        self.filePrint.close()
                except:
                    print(traceback.format_exc())
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(respMacchina.encode())
            def do_POST(self):
                tipo = 0
                try:
                    try:
                        self.filePrint = open('log/log.txt', 'a')
                        content_length = int(self.headers['Content-Length'])
                        body = self.rfile.read(content_length)
                        jsonBody = json.loads(body)
                        tipo = int(jsonBody['tipo'])
                        print('request tipo ' + str(tipo))
                        print(datetime.datetime.now().strftime('%d-%m-%Y %H:%M:%S.%f') + ' RECEIVED: ' + str(jsonBody), file=self.filePrint)
                        self.setResult('WAITING_RESP')
                        respMacchina = 'WAITING_RESP'
                        if tipo == 1:
                            importo = jsonBody['importo']
                            if jsonBody.get('opName')!= None:
                                opName = jsonBody['opName']
                            else:
                                opName = 'none'
                            operatore = opName.replace('/\\s+/', '%20')
                            if jsonBody.get('refundable')!= None:
                                refundable = int(jsonBody['refundable'])
                            else:
                                refundable = 1
                            if jsonBody.get('credit_card')!= None:
                                usePos = jsonBody['credit_card']
                            else:
                                usePos = 0
                            if jsonBody.get('payToken')!= None:
                                payToken = jsonBody['payToken']
                            else:
                                payToken = 0
                            stringCommand = 'reqPayment#' + str(importo) + '#' + operatore + '#' + str(refundable) + '#' + str(usePos) + '#' + str(payToken) + '#'
                        elif tipo == 2:
                            jsonDict = {}
                            jsonDict['tipo'] = tipo
                            id = jsonBody['id']
                            jsonDict['id'] = str(id)
                            pollRes = self.getStatusPayment(id)
                            if pollRes == None:
                                jsonDict['req_status'] = 1
                                jsonDict['mess'] = 104
                                respMacchina = json.dumps(jsonDict)
                            else:
                                jsonDict['req_status'] = 1
                                if pollRes[0] == 0:
                                    payment_status = 2
                                    respStatus = 'pending'
                                else:
                                    if pollRes[0] == 5:
                                        payment_status = 2
                                        respStatus = 'notCompleted'
                                    else:
                                        payment_status = 1
                                        if pollRes[0] == 1:
                                            respStatus = 'completed'
                                        else:
                                            if pollRes[0] == 2:
                                                respStatus = 'returned'
                                            else:
                                                if pollRes[0] == 3:
                                                    respStatus = 'partial'
                                                else:
                                                    if pollRes[0] == 4:
                                                        respStatus = 'deleted'
                                jsonDict['payment_status'] = payment_status
                                jsonDict['payment_details'] = {'amount': int(pollRes[1]), 'inserted': int(pollRes[2]), 'rest': int(pollRes[3]), 'status': respStatus}
                                respMacchina = json.dumps(jsonDict)
                        elif tipo == 3:
                            id = jsonBody['id']
                            tipo_ann = jsonBody['tipo_annullamento']
                            if jsonBody.get('opName')!= None:
                                opName = jsonBody['opName']
                            else:
                                opName = 'none'
                            operatore = opName.replace('/\\s+/', '%20')
                            stringCommand = 'deletePayment#' + str(id) + '#' + str(tipo_ann) + '#' + operatore + '#'
                        elif tipo == 5 or tipo == 6:
                            # Measured on 192.168.1.218 with an empty list:
                            # {"list_length": "0", "tipo": 5} -- no req_status
                            # at all, and the length is a string. Every other
                            # call carries req_status, so this one is the
                            # exception rather than the rule.
                            #
                            # Only the empty case was observed: whether a
                            # non-empty list also omits req_status, and what
                            # shape pending_list takes, is still unmeasured.
                            jsonDict = {}
                            jsonDict['tipo'] = tipo
                            rows = self.getPendingPayment()
                            jsonDict['list_length'] = str(len(rows))
                            if len(rows) > 0:
                                dictPending = {}
                                index = 0
                                for elem in rows:
                                    if tipo == 6:
                                        dictPending['id_' + str(index)] = [str(elem[0]), str(elem[1])]
                                    else:
                                        dictPending['id_' + str(index)] = str(elem[0])
                                    index += 1
                                jsonDict['pending_list'] = dictPending
                            print('ENDING ' + str(jsonDict))
                            respMacchina = json.dumps(jsonDict)
                        elif tipo == 10:
                            importo = jsonBody['importo']
                            if jsonBody.get('opName')!= None:
                                opName = jsonBody['opName']
                            else:
                                opName = 'none'
                            operatore = opName.replace('/\\s+/', '%20')
                            if jsonBody.get('taglio')!= None:
                                taglio = jsonBody['taglio']
                            else:
                                taglio = '0'
                            stringCommand = 'reqPrel#' + str(importo) + '#' + operatore + '#' + str(taglio) + '#'
                        elif tipo == 11:
                            id = jsonBody['id']
                            jsonDict = {}
                            prelInCorso = str(self.getDbData('PRELIEVO')).split('*')
                            if prelInCorso[0] == '0':
                                jsonDict['req_status'] = 2
                                jsonDict['tipo'] = 11
                                jsonDict['mess'] = 104
                                respMacchina = json.dumps(jsonDict)
                            else:
                                if prelInCorso[0] == '1':
                                    jsonDict['req_status'] = 1
                                    jsonDict['tipo'] = 11
                                    jsonDict['id'] = id
                                    jsonDict['withdraw_status'] = 2
                                    respMacchina = json.dumps(jsonDict)
                                else:
                                    amount = int(prelInCorso[1])
                                    paid = int(prelInCorso[2])
                                    jsonDict['req_status'] = 1
                                    jsonDict['tipo'] = 11
                                    jsonDict['id'] = id
                                    jsonDict['withdraw_status'] = 1
                                    jsonDict['payment_details'] = {'amount': amount, 'withdrawed': paid}
                                    respMacchina = json.dumps(jsonDict)
                                    self.setDbData('PRELIEVO', '0')
                        elif tipo == 20:
                            jsonDict = {}
                            jsonDict['tipo'] = 20
                            dictHopper = {}
                            dictHopper['error'] = 0
                            dictHopper['mess'] = 'OK'
                            dictHopper['stacker'] = int(self.getDbData('CASSA_MONETE'))
                            totHopper = 0
                            for i in [1, 2, 5, 10, 20, 50, 100, 200]:
                                # One read per coin: getDbCoins opens its own
                                # connection, and this used to call it five times
                                # for the same row.
                                coin = self.getDbCoins(i)
                                qty = int(coin[0])
                                minLevel = int(coin[1])
                                totHopper += qty * i
                                dictHopper['moneta_' + str(i)] = qty
                                # Alert 2 at one coin, not just at zero: measured
                                # on 192.168.1.218 with the 100c hopper holding
                                # exactly 1 (alert 2) while 20c and 50c held 2
                                # (alert 1). The boundary is pinned between 1 and
                                # 2, and is min_level-independent -- (0, min 5)
                                # and (4, min 5) land on different alerts, and
                                # (1, min 1) alerts at all, which no qty < min*k
                                # rule can produce. Note this differs from the
                                # recycler below, where one note is still only
                                # alert 1. The original rule never emitted 2.
                                #
                                # The 1/0 threshold stays the original constant
                                # 20. All 11 coin readings so far have qty < 20
                                # and qty < min_level agreeing, so they cannot
                                # tell the two apart. To settle it, load any
                                # denomination whose min_level is under 20 (50c,
                                # min 4) up to ~10 coins: alert 1 means the
                                # constant wins, alert 0 means min_level does.
                                if qty <= 1:
                                    dictHopper['moneta_' + str(i) + '_alert'] = 2
                                elif qty < 20:
                                    dictHopper['moneta_' + str(i) + '_alert'] = 1
                                else:
                                    dictHopper['moneta_' + str(i) + '_alert'] = 0
                                dictHopper['moneta_' + str(i) + '_accept'] = int(coin[3])
                                dictHopper['moneta_' + str(i) + '_recycle'] = int(coin[4])
                                dictHopper['moneta_' + str(i) + '_min_level'] = minLevel
                                dictHopper['moneta_' + str(i) + '_max_level'] = int(coin[2])
                                dictHopper['moneta_' + str(i) + '_cashbox'] = 0
                            dictHopper['totalInRecycle'] = totHopper
                            dictRecycler = {}
                            dictRecycler['error'] = 0
                            dictRecycler['mess'] = 'OK'
                            dictRecycler['stacker'] = str(int(self.getDbData('CASSA_BANCONOTE')))
                            dictRecycler['detailNotesStacker'] = self.getStackerDetails()
                            totRecycler = 0
                            numCass = int(self.getDbData('JCM')) + 1
                            for i in range(1, numCass):
                                valoreCassetta = int(self.getDbRecycler(i)[0])
                                qty = int(self.getDbRecycler(i)[1])
                                totRecycler += qty * valoreCassetta
                                minLevel = self.getLivelliMinimiBanconote(i)
                                tempDict = {}
                                tempDict['valore'] = valoreCassetta
                                tempDict['quantita'] = str(qty)
                                # Constant threshold, NOT min_level. Measured on
                                # 192.168.1.218 with notes loaded: cassette 3
                                # has min_level 0 and still reports alert 1 at
                                # one note, so the configured minimum plays no
                                # part. A min_level version of this rule was
                                # tried and falsified by that reading.
                                #
                                # Zero, not <= 1, is the alert 2 boundary here:
                                # one note is alert 1 on all three cassettes
                                # measured. The hopper above draws that line one
                                # step higher (one coin is already alert 2), so
                                # the two peripherals do NOT share a rule.
                                if qty == 0:
                                    tempDict['alert'] = 2
                                elif qty < 6:
                                    tempDict['alert'] = 1
                                else:
                                    tempDict['alert'] = 0
                                tempDict['min_level'] = str(minLevel)
                                tempDict['max_level'] = str(self.getLivelliMassimiBanconote(i))
                                dictRecycler['banconota_' + str(i)] = tempDict
                            dictRecycler['totalInRecycle'] = totRecycler
                            jsonDict['recycler'] = dictRecycler
                            jsonDict['hopper'] = dictHopper
                            respMacchina = json.dumps(jsonDict)
                        elif tipo == 23:
                            jsonDict = {}
                            jsonDict['tipo'] = 23
                            jsonDict['req_status'] = 1
                            jsonDict['recyclerUsed'] = 'JCM'
                            total_payments = 0
                            total_in = 0
                            total_out = 0
                            resp = self.getTotalPayments()
                            if resp!= None and len(resp) > 0 and (resp[0]!= None):
                                        total_payments = int(resp[0])
                                        total_in = int(resp[1])
                                        total_out = int(resp[2])
                            currentContent = self.getTotalContent() + int(self.getDbData('CASSA_MONETE')) + int(self.getDbData('CASSA_BANCONOTE'))
                            jsonDict['summary'] = ['1585304437', currentContent, total_payments, 0, total_payments, total_in, 0, 0, self.getTotalIn(), self.getTotalOut()]
                            respMacchina = json.dumps(jsonDict)
                        elif tipo == 30:
                            acceptAll = str(jsonBody['acceptAll'])
                            stringCommand = 'refillStart#' + acceptAll
                        elif tipo == 31:
                            stringCommand = 'refillEnd#'
                        elif tipo == 32:
                            print(jsonBody)
                            if int(self.getDbData('JCM')) == 2:
                                for i in [1, 2]:
                                    if jsonBody.get('refill').get('cassette_refill_' + str(i))!= None:
                                        numNotes = int(jsonBody.get('refill').get('cassette_refill_' + str(i)))
                                        self.setLivelliBanconote(i, numNotes)
                            for i in [1, 2, 5, 10, 20, 50, 100, 200]:
                                if jsonBody.get('refill').get('hopper_refill_' + str(i))!= None:
                                    numCoins = int(jsonBody.get('refill').get('hopper_refill_' + str(i)))
                                    self.setLivelliMonete(i, numCoins)
                            jsonDict = {}
                            jsonDict['req_status'] = 1
                            jsonDict['tipo'] = tipo
                            respMacchina = json.dumps(jsonDict)
                        elif tipo == 33:
                            stringCommand = 'refillPoll#'
                        elif tipo == 50:
                            tipo = jsonBody['full']
                            stringCommand = 'svuotaMonete#' + str(tipo)
                        elif tipo == 51:
                            tipo = jsonBody['full']
                            stringCommand = 'svuotaBanconote#' + str(tipo)
                        elif tipo == 52:
                            perif = int(jsonBody['peripheral'])
                            totaleSvuotato = 0
                            if perif == 0:
                                totaleSvuotato += int(self.getDbData('CASSA_MONETE'))
                                self.setDbData('CASSA_MONETE', '0')
                            else:
                                if perif == 1:
                                    totaleSvuotato += int(self.getDbData('CASSA_BANCONOTE'))
                                    self.setDbData('CASSA_BANCONOTE', '0')
                                    self.resetContentStacker()
                                else:
                                    if perif == 2:
                                        totaleSvuotato += int(self.getDbData('CASSA_MONETE'))
                                        totaleSvuotato += int(self.getDbData('CASSA_BANCONOTE'))
                                        self.setDbData('CASSA_MONETE', '0')
                                        self.setDbData('CASSA_BANCONOTE', '0')
                                        self.resetContentStacker()
                            self.updateOpDone('SVUOTA', totaleSvuotato)
                            jsonDict = {}
                            jsonDict['req_status'] = 1
                            jsonDict['tipo'] = tipo
                            respMacchina = json.dumps(jsonDict)
                        elif tipo == 53:
                            svuotamentoInCorso = int(self.getDbData('SVUOTAMENTO'))
                            jsonDict = {}
                            jsonDict['req_status'] = 1
                            jsonDict['tipo'] = 53
                            jsonDict['empty_status'] = svuotamentoInCorso
                            respMacchina = json.dumps(jsonDict)
                        elif tipo == 60:
                            total_payments = 0
                            total_in = 0
                            total_out = 0
                            resp = self.getTotalPayments()
                            if resp!= None and len(resp) > 0 and (resp[0]!= None):
                                        total_payments = int(resp[0])
                                        total_in = int(resp[1])
                                        total_out = int(resp[2])
                            jsonDict = {}
                            jsonDict['req_status'] = 1
                            jsonDict['tipo'] = 60
                            jsonDict['date'] = int(time.time())
                            jsonDict['start_date'] = self.getDbData('LAST_CHIUSURA')
                            self.setDbData('LAST_CHIUSURA', jsonDict['date'])
                            jsonDict['total_in'] = total_in
                            jsonDict['total_out'] = total_out
                            jsonDict['total_payments'] = total_payments
                            jsonDict['total_operator_in'] = self.getTotalIn()
                            jsonDict['total_operator_out'] = self.getTotalOut()
                            jsonDict['total_content'] = self.getTotalContent() + int(self.getDbData('CASSA_MONETE')) + int(self.getDbData('CASSA_BANCONOTE'))
                            self.resetTotalPayments()
                            self.resetTotalInOut()
                            respMacchina = json.dumps(jsonDict)
                        elif tipo == 65:
                            jsonDict = {}
                            jsonDict['req_status'] = 1
                            jsonDict['tipo'] = 60
                            jsonDict['date'] = int(time.time())
                            id = jsonBody['id']
                            rimborso = self.getRimborso(id)
                            refundable = int(rimborso[2])
                            dovuto = int(rimborso[1])
                            stato = int(rimborso[0])
                            if stato!= 1 and stato!= 3 or refundable == (-2) or refundable == dovuto:
                                jsonDict['req_status'] = 2
                                jsonDict['mess'] = 165
                                respMacchina = json.dumps(jsonDict)
                            else:
                                if refundable < 0:
                                    refundable = 0
                                stringCommand = 'refund#' + str(id) + '#' + str(dovuto) + '#' + str(refundable)
                        elif tipo == 66:
                            id = jsonBody['id']
                            jsonDict = {}
                            jsonDict['req_status'] = 1
                            jsonDict['tipo'] = 66
                            jsonDict['id'] = id
                            result = self.getRefundStatus(id)
                            dovuto = int(result[0])
                            refund = int(result[1])
                            if refund < 0:
                                refund = 0
                            toRefund = dovuto - refund
                            if toRefund == 0:
                                toRefund = dovuto
                            jsonDict['toRefund'] = toRefund
                            jsonDict['refunded'] = refund
                            if int(result[2]) == 0:
                                jsonDict['refund_status'] = 'completed'
                            else:
                                jsonDict['refund_status'] = 'pending'
                            respMacchina = json.dumps(jsonDict)
                        elif tipo == 67:
                            data = jsonBody['refundDay']
                            s = data + ' 00:00:00'
                            startDate = int(time.mktime(datetime.datetime.strptime(s, '%d/%m/%Y %H:%M:%S').timetuple()))
                            s = data + ' 23:59:59'
                            endDate = int(time.mktime(datetime.datetime.strptime(s, '%d/%m/%Y %H:%M:%S').timetuple()))
                            allPayments = self.getAllPayments(startDate, endDate)
                            jsonDict = {}
                            jsonDict['req_status'] = 1
                            jsonDict['tipo'] = 65
                            arrayPayments = []
                            for elem in allPayments:
                                stato = int(elem[2])
                                refundable = int(elem[8])
                                dovuto = int(elem[3])
                                inserted = int(elem[4])
                                if stato!= 1 and stato!= 3 or refundable == (-2) or refundable == dovuto:
                                    pass
                                else:
                                    if refundable < 0:
                                        refundable = 0
                                    dict = {}
                                    dict['amount'] = dovuto
                                    dict['code'] = str(elem[1])
                                    dict['refunded'] = refundable
                                    dict['inserted'] = inserted
                                    arrayPayments.append(dict)
                            jsonDict['refund_list'] = arrayPayments
                            respMacchina = json.dumps(jsonDict)
                        elif tipo == 70:
                            # 192.168.1.218 does not implement this: it answers
                            # {"mess": 102, "req_status": 2}. This used to return
                            # two invented withdrawals with fixed dates, which
                            # was worse than useless -- a client testing against
                            # the simulator saw data the real machine never
                            # sends. Same for tipo 72 and 73 below.
                            jsonDict = {}
                            jsonDict['req_status'] = 2
                            jsonDict['mess'] = 102
                            respMacchina = json.dumps(jsonDict)
                        elif tipo == 71:
                            dateStart = jsonBody['start_date']
                            dateEnd = jsonBody['end_date']
                            allPayments = self.getAllPayments(dateStart, dateEnd)
                            jsonDict = {}
                            jsonDict['req_status'] = 1
                            arrayPayments = []
                            for elem in allPayments:
                                pollRes = int(elem[2])
                                if pollRes == 0:
                                    respStatus = 'pending'
                                else:
                                    if pollRes == 5:
                                        respStatus = 'notCompleted'
                                    else:
                                        if pollRes == 1:
                                            respStatus = 'completed'
                                        else:
                                            if pollRes == 2:
                                                respStatus = 'returned'
                                            else:
                                                if pollRes == 3:
                                                    respStatus = 'partial'
                                                else:
                                                    if pollRes == 4:
                                                        respStatus = 'deleted'
                                refunded = int(elem[8])
                                if refunded < 0:
                                    refunded = 0
                                payment = {'date': str(elem[0]), 'id': str(elem[1]), 'status': respStatus, 'amount': int(elem[3]), 'inserted': int(elem[4]), 'rest': int(elem[5]), 'refund': refunded, 'operator': str(elem[6])}
                                # cancelled_by only rides along on payments that
                                # were actually cancelled. Measured on
                                # 192.168.1.218 over 30 payments: present on all
                                # 11 'deleted' and both 'returned', absent from
                                # all 17 'completed'. Keying off ANNULLATO rather
                                # than a status whitelist because 'pending',
                                # 'partial' and 'notCompleted' never appeared in
                                # that sample -- the column is set exactly when
                                # someone cancels, whatever the resulting state.
                                if elem[7] != None and str(elem[7]) != '':
                                    payment['cancelled_by'] = str(elem[7])
                                arrayPayments.append(payment)
                            jsonDict['tipo'] = 71
                            jsonDict['payments'] = arrayPayments
                            respMacchina = json.dumps(jsonDict)
                        elif tipo == 72:
                            # Not implemented on 192.168.1.218 -- see tipo 70.
                            jsonDict = {}
                            jsonDict['req_status'] = 2
                            jsonDict['mess'] = 102
                            respMacchina = json.dumps(jsonDict)
                        elif tipo == 73:
                            # Not implemented on 192.168.1.218 -- see tipo 70.
                            jsonDict = {}
                            jsonDict['req_status'] = 2
                            jsonDict['mess'] = 102
                            respMacchina = json.dumps(jsonDict)
                        elif tipo == 82:
                            jsonDict = {}
                            jsonDict['req_status'] = 1
                            jsonDict['tipo'] = tipo
                            jsonDict['version'] = 'SIM v' + self.getDbData('VERSION')
                            # Measured on 192.168.1.218: tipo 82 also carries
                            # the two peripheral firmware strings. Kept in
                            # PROPERTIES so they travel with the database.
                            jsonDict['fw_hopper'] = self.getDbData('FW_HOPPER')
                            jsonDict['fw_recycler'] = self.getDbData('FW_RECYCLER')
                            respMacchina = json.dumps(jsonDict)
                        elif tipo == 90:
                            print(jsonBody)
                            for i in [1, 2, 5, 10, 20, 50, 100, 200]:
                                if jsonBody.get('config').get('hopper_min_level_' + str(i))!= None:
                                    min_level = int(jsonBody.get('config').get('hopper_min_level_' + str(i)))
                                    self.setLivelliMinimiMonete(i, min_level)
                                    # The hopper max follows the min, 40 above
                                    # it. Measured on 192.168.1.218: a tipo 90
                                    # setting only hopper_min_level_5 (44 -> 60)
                                    # moved max_level 84 -> 100 by itself, and
                                    # all eight denominations sit at exactly
                                    # min + 40. Recyclers do NOT do this -- every
                                    # cassette is capped at 70 whatever its min
                                    # -- so this stays hopper-only.
                                    #
                                    # Ambiguous on one write: 'min + 40' and
                                    # 'preserve the old span' both fit, because
                                    # every span on that machine is already 40.
                                    # An explicit hopper_max_level_N below still
                                    # overrides this, as it is applied after.
                                    self.setLivelliMassimiMonete(i, min_level + 40)
                                if jsonBody.get('config').get('hopper_max_level_' + str(i))!= None:
                                    max_level = int(jsonBody.get('config').get('hopper_max_level_' + str(i)))
                                    self.setLivelliMassimiMonete(i, max_level)
                                if jsonBody.get('config').get('hopper_accept_' + str(i))!= None:
                                    accetta = int(jsonBody.get('config').get('hopper_accept_' + str(i)))
                                    self.setAccettaMonete(i, accetta)
                                if jsonBody.get('config').get('hopper_recycle_' + str(i))!= None:
                                    ricicla = int(jsonBody.get('config').get('hopper_recycle_' + str(i)))
                                    self.setRiciclaMonete(i, ricicla)
                            for i in range(1, 5):
                                if jsonBody.get('config').get('cassette_min_level_' + str(i))!= None:
                                    min_level = int(jsonBody.get('config').get('cassette_min_level_' + str(i)))
                                    self.setLivelliMinimiBanconote(i, min_level)
                                if jsonBody.get('config').get('cassette_max_level_' + str(i))!= None:
                                    max_level = int(jsonBody.get('config').get('cassette_max_level_' + str(i)))
                                    self.setLivelliMassimiBanconote(i, max_level)
                                if jsonBody.get('config').get('cassette_denom_' + str(i))!= None:
                                    denom = int(jsonBody.get('config').get('cassette_denom_' + str(i)))
                                    if denom in [500, 1000, 2000, 5000, 10000]:
                                        self.setCassetteDenom(i, denom)
                            jsonDict = {}
                            jsonDict['req_status'] = 1
                            jsonDict['tipo'] = tipo
                            respMacchina = json.dumps(jsonDict)
                        elif tipo == 91:
                            if jsonBody.get('config').get('single_payment')!= None:
                                print('SINGLE PAYMENT ' + str(jsonBody.get('config').get('single_payment')))
                                self.setDbData('SINGLE_PAYMENT', str(jsonBody.get('config').get('single_payment')))
                            jsonDict = {}
                            jsonDict['req_status'] = 1
                            jsonDict['tipo'] = tipo
                            respMacchina = json.dumps(jsonDict)
                        elif tipo == 12 or tipo == 40 or tipo == 41 or (tipo == 55) or (tipo == 81):
                            jsonDict = {}
                            jsonDict['req_status'] = 1
                            jsonDict['tipo'] = tipo
                            respMacchina = json.dumps(jsonDict)
                        else:
                            jsonDict = {}
                            jsonDict['req_status'] = 2
                            jsonDict['mess'] = 101
                            respMacchina = json.dumps(jsonDict)
                        if respMacchina == 'WAITING_RESP':
                            self.objectEmit.signal1.emit(stringCommand)
                            respMacchina = self.getResult()
                            while respMacchina == 'WAITING_RESP':
                                time.sleep(0.05)
                                respMacchina = self.getResult()
                        self.send_response(200)
                        self.end_headers()
                        response = BytesIO()
                        response.write(respMacchina.encode())
                        print(datetime.datetime.now().strftime('%d-%m-%Y %H:%M:%S.%f') + ' RESPONSE: ' + str(respMacchina), file=self.filePrint)
                        self.wfile.write(response.getvalue())
                        self.setResult('0')
                    except:
                        print('ERRORE')
                        print(traceback.format_exc())
                        jsonDict = {}
                        jsonDict['req_status'] = 2
                        jsonDict['tipo'] = tipo
                        jsonDict['mess'] = 100
                        respMacchina = json.dumps(jsonDict)
                        self.send_response(200)
                        self.end_headers()
                        response = BytesIO()
                        response.write(respMacchina.encode())
                        print(datetime.datetime.now().strftime('%d-%m-%Y %H:%M:%S.%f') + ' RESPONSE: ' + str(respMacchina), file=self.filePrint)
                        self.wfile.write(response.getvalue())
                        self.setResult('0')
                finally:
                    self.filePrint.close()

        class ThreadedTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
            socketserver.TCPServer.allow_reuse_address = True
            socketserver.TCPServer.request_queue_size = 1024
            def process_request(self, request, client_address):
                """Start a new thread to process the request."""
                num = threading.active_count()
                if num > 50:
                    self.shutdown_request(request)
                else:
                    t = threading.Thread(target=self.process_request_thread, args=(request, client_address))
                    t.daemon = self.daemon_threads
                    t.start()
            def handle_error(self, request, client_address):
                # Ported: sys.exc_clear() is Python 2 only. The override exists to
                # swallow per-request errors instead of logging them.
                pass
        def __init__(self, parent=None):
            QThread.__init__(self, parent)
        def makeServer(self, port, useTls):
            server = self.ThreadedTCPServer(('0.0.0.0', port), self.myHdl)
            if useTls:
                # Ported: ssl.wrap_socket() was removed in Python 3.12.
                context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
                context.load_cert_chain('server.pem')
                server.socket = context.wrap_socket(server.socket, server_side=True)
            return server
        def run(self):
            self.myHdl = self.myHandler
            self.myHdl.objectEmit = self
            # Bind everything before serving anything. One listener failing --
            # port 80 already taken by IIS, server.pem missing -- must not cost
            # us the others, so it is reported and skipped. All listeners share
            # the one handler class, so whichever sockets come up serve the same
            # API against the same UI.
            servers = []
            for port, useTls in LISTENERS:
                try:
                    servers.append(self.makeServer(port, useTls))
                except Exception:
                    print('server FAILED on port ' + str(port))
                    print(traceback.format_exc())
                else:
                    if useTls:
                        print('server https on port ' + str(port))
                    else:
                        print('server http (no TLS) on port ' + str(port))
            if not servers:
                # Returning leaves the UI up and the API deaf, which is poor --
                # but raising here is worse: PyQt aborts the process on an
                # unhandled exception in run(), so the window would vanish and
                # the recipient of a --windowed build would see nothing at all.
                # The per-listener failures above say why, in log/console.log.
                print('NO LISTENER STARTED -- the simulator will not answer any command')
                return
            # serve_forever() blocks, so every listener but the last gets a
            # thread of its own and the last one keeps this QThread alive.
            for server in servers[:-1]:
                t = threading.Thread(target=server.serve_forever)
                t.daemon = True
                t.start()
            servers[-1].serve_forever()
    def __init__(self):
        if self.__instance is None:
            ThreadServerQT.__instance = ThreadServerQT.__ThreadServerQT()
        self.__dict__['_ThreadServerQT__instance'] = ThreadServerQT.__instance

    def getInstance(self):
        return self.__instance
